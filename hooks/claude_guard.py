"""Claude Code cost-control hook.

Handles:
- UserPromptSubmit: warns on stale >1h resumes above 100K tokens and context above 120K/150K.
- SessionStart (compact): re-injects branch, recent commits and decision-file pointers after
  auto-compaction so long unattended runs never lose upfront decisions.
- PreToolUse (Read): blocks repeated reads of the same image path, excessive image buildup,
  and unbounded reads of large data/log files in main threads (subagents are exempt).
- PreToolUse (Bash): blocks polling sleep commands (>= 10s) and long shell sleep loops.
- PreToolUse (WebFetch / orchestrator_capabilities): nudges repeated web fetches into
  disposable subagents and flags redundant capability lookups.
- PostToolUse: injects a rate-limited alert above 150K tokens to flush decisions to disk
  without stopping unattended runs early.
"""

from __future__ import annotations

import contextlib
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp")
DATA_EXTS = (".log", ".jsonl", ".json", ".csv", ".tsv", ".lock", ".svg", ".map", ".txt", ".xml", ".sql")
ANCHOR_FILES = ("PLAN.md", "SPEC.md", "DECISIONS.md", "DESIGN.md", "AGENTS.md", "test-results/HANDOFF.md")

CONTEXT_SOFT_WARN = 120_000
CONTEXT_HARD_WARN = 150_000
STALE_IDLE_SECONDS = 3600
STALE_MIN_CONTEXT = 100_000
MAX_SAME_IMAGE_READS = 2
WARN_TOTAL_IMAGE_READS = 6
MAX_TOTAL_IMAGE_READS = 12
MAX_UNBOUNDED_DATA_FILE_BYTES = 65_536
MIN_BLOCKED_SLEEP_SECONDS = 10
WARN_WEBFETCH_CALLS = 2
POST_TOOL_WARN_INTERVAL = 10
TAIL_READ_BYTES = 131_072

_SLEEP_RE = re.compile(
    r"^\s*(?:sleep\s+(\d+(?:\.\d+)?)|start-sleep\s+(?:-(?:seconds|s)\s+)?(\d+(?:\.\d+)?))\b",
    re.IGNORECASE,
)
_LOOP_SLEEP_RE = re.compile(
    r"\b(?:for|while)\b.*\b(?:sleep|start-sleep)\b",
    re.IGNORECASE | re.DOTALL,
)
_LOCALHOST_PROBE_RE = re.compile(r"\b(?:localhost|127\.0\.0\.1|::1)\b", re.IGNORECASE)
_GIT_BASH_DRIVE_RE = re.compile(r"^/([a-zA-Z])/(.*)$")


def normalize_path(path: str) -> str:
    cleaned = path.strip().strip('"').strip("'").replace("\\", "/")
    m = _GIT_BASH_DRIVE_RE.match(cleaned)
    if m:
        cleaned = f"{m.group(1).lower()}:/{m.group(2)}"
    return cleaned.lower()


def is_image_path(path: str) -> bool:
    return normalize_path(path).endswith(IMAGE_EXTS)


def is_data_path(path: str) -> bool:
    return normalize_path(path).endswith(DATA_EXTS)


def is_subagent_transcript(transcript_path: str) -> bool:
    norm = transcript_path.replace("\\", "/").lower()
    return "/subagents/" in norm


def read_latest_usage(transcript_path: str) -> tuple[int, float | None]:
    """Return (latest_context_tokens, latest_timestamp_epoch) from the tail of a transcript."""
    p = pathlib.Path(transcript_path)
    if not p.is_file():
        return 0, None
    size = p.stat().st_size
    with p.open("rb") as fh:
        if size > TAIL_READ_BYTES:
            fh.seek(size - TAIL_READ_BYTES)
            fh.readline()
        lines = fh.read().decode("utf-8", errors="ignore").splitlines()

    for line in reversed(lines):
        if '"usage"' not in line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("type") != "assistant":
            continue
        usage = (obj.get("message") or {}).get("usage")
        if not isinstance(usage, dict):
            continue
        ctx = (
            int(usage.get("input_tokens", 0))
            + int(usage.get("cache_read_input_tokens", 0))
            + int(usage.get("cache_creation_input_tokens", 0))
        )
        if ctx <= 0:
            continue
        ts_epoch = None
        ts_str = obj.get("timestamp")
        if isinstance(ts_str, str):
            with contextlib.suppress(ValueError):
                ts_epoch = datetime.datetime.fromisoformat(ts_str).timestamp()
        return ctx, ts_epoch
    return 0, None


def count_active_image_reads(transcript_path: str) -> tuple[int, dict[str, int]]:
    """Count image Read calls since the latest compaction summary in the transcript."""
    p = pathlib.Path(transcript_path)
    if not p.is_file():
        return 0, {}
    total = 0
    per_path: dict[str, int] = {}
    with p.open("r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if '"isCompactSummary":true' in line or '"isCompactSummary": true' in line:
                total = 0
                per_path.clear()
                continue
            if '"Read"' not in line:
                continue
            lower = line.lower()
            if not any(ext in lower for ext in IMAGE_EXTS):
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("type") != "assistant":
                continue
            content = (obj.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "Read":
                    fp = str((block.get("input") or {}).get("file_path", ""))
                    if fp and is_image_path(fp):
                        key = normalize_path(fp)
                        per_path[key] = per_path.get(key, 0) + 1
                        total += 1
    return total, per_path


def count_active_tool_calls(transcript_path: str, tool_name: str) -> int:
    """Count calls to a named tool since the latest compaction summary."""
    p = pathlib.Path(transcript_path)
    if not p.is_file():
        return 0
    count = 0
    needle = f'"{tool_name}"'
    with p.open("r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if '"isCompactSummary":true' in line or '"isCompactSummary": true' in line:
                count = 0
                continue
            if needle not in line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("type") != "assistant":
                continue
            content = (obj.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == tool_name:
                    count += 1
    return count


def find_polling_sleep(command: str) -> str | None:
    """Return a short description if command contains a polling sleep, else None."""
    head = command.split("<<", 1)[0]
    for segment in re.split(r"[;\n]|&&|\|\|", head):
        m = _SLEEP_RE.match(segment)
        if not m:
            continue
        raw = m.group(1) or m.group(2)
        try:
            seconds = float(raw)
        except ValueError:
            continue
        if seconds >= MIN_BLOCKED_SLEEP_SECONDS:
            return f"{seconds:g}s sleep"
    if _LOOP_SLEEP_RE.search(head) and not _LOCALHOST_PROBE_RE.search(head):
        return "shell polling loop with sleep"
    return None


def _run_git(cwd: pathlib.Path, args: list[str]) -> str:
    try:
        proc = subprocess.run(
            ["git", "-C", str(cwd), *args],
            text=True,
            capture_output=True,
            timeout=2,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return proc.stdout.strip() if proc.returncode == 0 else ""


def _state_path(session_id: str) -> pathlib.Path:
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", session_id or "default")[:64]
    return pathlib.Path(tempfile.gettempdir()) / f"claude-cost-guard-{safe}.json"


def _load_state(session_id: str) -> dict[str, int]:
    sp = _state_path(session_id)
    if not sp.is_file():
        return {"post_calls": 0, "last_warn_call": -POST_TOOL_WARN_INTERVAL}
    with contextlib.suppress(OSError, json.JSONDecodeError, ValueError, TypeError):
        data = json.loads(sp.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {
                "post_calls": int(data.get("post_calls", 0)),
                "last_warn_call": int(data.get("last_warn_call", -POST_TOOL_WARN_INTERVAL)),
            }
    return {"post_calls": 0, "last_warn_call": -POST_TOOL_WARN_INTERVAL}


def _save_state(session_id: str, state: dict[str, int]) -> None:
    with contextlib.suppress(OSError):
        _state_path(session_id).write_text(json.dumps(state), encoding="utf-8")


def handle_session_start(payload: dict) -> dict | None:
    """Re-anchor branch, commits and decision files right after compaction."""
    cwd_raw = str(payload.get("cwd") or "")
    if not cwd_raw:
        return None
    cwd = pathlib.Path(cwd_raw)
    if not cwd.is_dir():
        return None

    parts: list[str] = ["[cost-guard] Post-compaction anchor."]
    branch = _run_git(cwd, ["branch", "--show-current"])
    if branch:
        parts.append(f"Branch: {branch}.")
    commits = _run_git(cwd, ["log", "--oneline", "-3"])
    if commits:
        parts.append("Recent commits: " + " | ".join(commits.splitlines()) + ".")
    status = _run_git(cwd, ["status", "--short"])
    if status:
        lines = status.splitlines()
        shown = ", ".join(lines[:8])
        suffix = f" (+{len(lines) - 8} more)" if len(lines) > 8 else ""
        parts.append(f"Dirty files: {shown}{suffix}.")
    anchors = [rel for rel in ANCHOR_FILES if (cwd / rel).is_file()]
    if anchors:
        parts.append("Decision files on disk: " + ", ".join(anchors) + ".")
    parts.append(
        "Re-read only the decision file you need to stay aligned with agreed choices, "
        "and continue unattended unless blocked on an irreversible action."
    )
    return {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": " ".join(parts),
        }
    }


def handle_user_prompt_submit(payload: dict, now_epoch: float | None = None) -> dict | None:
    transcript = str(payload.get("transcript_path") or "")
    if not transcript or is_subagent_transcript(transcript):
        return None
    ctx, last_ts = read_latest_usage(transcript)
    if ctx <= 0:
        return None
    now = now_epoch if now_epoch is not None else datetime.datetime.now(datetime.UTC).timestamp()
    notes: list[str] = []
    if last_ts is not None:
        idle = now - last_ts
        if idle > STALE_IDLE_SECONDS and ctx >= STALE_MIN_CONTEXT:
            mins = int(idle // 60)
            notes.append(
                f"[cost-guard] Stale session: {ctx:,} tokens after {mins}m idle (1h cache expired). "
                "Resuming rewrites the full prefix at 2x cost. Prefer a <=40-line handoff in a fresh thread or run /compact."
            )
    if ctx >= CONTEXT_HARD_WARN:
        notes.append(
            f"[cost-guard] Context is {ctx:,} tokens (above {CONTEXT_HARD_WARN:,} target). "
            "Write a <=40-line handoff and continue in a fresh thread, or run /compact."
        )
    elif ctx >= CONTEXT_SOFT_WARN:
        notes.append(
            f"[cost-guard] Context is {ctx:,} tokens. Offload searches, large logs and image checks to an Agent subagent."
        )
    if not notes:
        return None
    return {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": " ".join(notes),
        }
    }


def handle_pre_tool_use(payload: dict) -> dict | None:
    tool_name = str(payload.get("tool_name") or "")
    tool_input = payload.get("tool_input") or {}
    transcript = str(payload.get("transcript_path") or "")
    is_sub = bool(transcript and is_subagent_transcript(transcript))

    if tool_name == "Bash":
        command = str(tool_input.get("command") or "")
        reason = find_polling_sleep(command)
        if reason is not None:
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": (
                        f"Blocked {reason}. Polling with sleep burns a cached context read on every turn. "
                        "Do not shorten sleep to loop; run the command with run_in_background or use "
                        "t3_background_wait, t3_thread_wait or ScheduleWakeup instead."
                    ),
                }
            }
        return None

    if tool_name == "Read" and not is_sub:
        fp = str(tool_input.get("file_path") or "")
        if not fp:
            return None
        if is_image_path(fp):
            total, per_path = count_active_image_reads(transcript) if transcript else (0, {})
            key = normalize_path(fp)
            seen = per_path.get(key, 0)
            if seen >= MAX_SAME_IMAGE_READS:
                return {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": (
                            f"Blocked repeated image Read ({pathlib.Path(fp).name}, already read {seen} times in this context). "
                            "Old image bytes stay cached on every later turn. Use the Agent tool to inspect the image in a "
                            "disposable subagent and return text findings, or combine frames into one contact sheet."
                        ),
                    }
                }
            if total >= MAX_TOTAL_IMAGE_READS:
                return {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": (
                            f"Blocked image Read ({total} images already in this context). "
                            "Use the Agent tool to inspect further screenshots in a disposable subagent and return text findings."
                        ),
                    }
                }
            if total >= WARN_TOTAL_IMAGE_READS:
                return {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "additionalContext": (
                            f"[cost-guard] {total} images are already cached in this thread. "
                            "Use the Agent tool for further screenshot checks or combine frames into one contact sheet."
                        ),
                    }
                }
            return None

        if is_data_path(fp) and tool_input.get("limit") is None:
            target = pathlib.Path(fp)
            if target.is_file():
                size = target.stat().st_size
                if size > MAX_UNBOUNDED_DATA_FILE_BYTES:
                    kb = size // 1024
                    return {
                        "hookSpecificOutput": {
                            "hookEventName": "PreToolUse",
                            "permissionDecision": "deny",
                            "permissionDecisionReason": (
                                f"Blocked unbounded Read on large data file ({target.name}, {kb} KB). "
                                "Reading large logs or JSON inline caches thousands of tokens on every later turn. "
                                "Pass offset and limit, filter with rg or python, or use the Agent tool."
                            ),
                        }
                    }
        return None

    if tool_name == "WebFetch" and not is_sub and transcript:
        seen = count_active_tool_calls(transcript, "WebFetch")
        if seen >= WARN_WEBFETCH_CALLS:
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "additionalContext": (
                        f"[cost-guard] {seen} WebFetch calls are already cached in this thread. "
                        "Route further web research to a disposable Agent subagent and return only extracted facts."
                    ),
                }
            }
        return None

    if tool_name == "mcp__t3-code__orchestrator_capabilities" and transcript:
        seen = count_active_tool_calls(transcript, tool_name)
        if seen >= 1:
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "additionalContext": (
                        "[cost-guard] orchestrator_capabilities was already fetched in this context. "
                        "Reuse the earlier result unless an error or provider change happened."
                    ),
                }
            }
    return None


def handle_post_tool_use(payload: dict) -> dict | None:
    transcript = str(payload.get("transcript_path") or "")
    if not transcript or is_subagent_transcript(transcript):
        return None
    p = pathlib.Path(transcript)
    if not p.is_file() or p.stat().st_size < 200_000:
        return None
    session_id = str(payload.get("session_id") or p.stem)
    state = _load_state(session_id)
    state["post_calls"] += 1
    if state["post_calls"] - state["last_warn_call"] < POST_TOOL_WARN_INTERVAL:
        _save_state(session_id, state)
        return None
    ctx, _ = read_latest_usage(transcript)
    if ctx < CONTEXT_HARD_WARN:
        _save_state(session_id, state)
        return None
    state["last_warn_call"] = state["post_calls"]
    _save_state(session_id, state)
    return {
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": (
                f"[cost-guard] Live context is {ctx:,} tokens. Flush active decisions and progress to a short file on disk "
                "so auto-compaction preserves them, offload noisy checks to Agent subagents, and keep working. "
                "Only stop for a fresh thread if a supervisor asked for one or the task is complete."
            ),
        }
    }


def dispatch(payload: dict) -> dict | None:
    event = str(payload.get("hook_event_name") or "")
    if event == "SessionStart":
        return handle_session_start(payload)
    if event == "UserPromptSubmit":
        return handle_user_prompt_submit(payload)
    if event == "PreToolUse":
        return handle_pre_tool_use(payload)
    if event == "PostToolUse":
        return handle_post_tool_use(payload)
    return None


def main() -> int:
    try:
        raw = sys.stdin.read().lstrip("\ufeff")
        if not raw.strip():
            return 0
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            return 0
        result = dispatch(payload)
        if result is not None:
            sys.stdout.write(json.dumps(result) + "\n")
    except (json.JSONDecodeError, OSError, ValueError, TypeError):
        if os.environ.get("CLAUDE_COST_GUARD_DEBUG") == "1":
            raise
    return 0


if __name__ == "__main__":
    sys.exit(main())
