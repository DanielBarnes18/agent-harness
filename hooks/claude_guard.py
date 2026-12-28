"""Claude Code cost-control hook.

Handles:
- UserPromptSubmit: warns on stale >1h resumes above 100K tokens and context above 120K/150K.
- PreToolUse (Read): blocks repeated reads of the same image path and excessive image buildup
  in long-lived main threads (subagents are exempt).
- PreToolUse (Bash): blocks polling sleep commands (>= 15s) that burn cached turns.
- PostToolUse: injects a rate-limited live context warning once the session passes 150K tokens.
"""

from __future__ import annotations

import contextlib
import datetime
import json
import os
import pathlib
import re
import sys
import tempfile

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp")
CONTEXT_SOFT_WARN = 120_000
CONTEXT_HARD_WARN = 150_000
STALE_IDLE_SECONDS = 3600
STALE_MIN_CONTEXT = 100_000
MAX_SAME_IMAGE_READS = 2
WARN_TOTAL_IMAGE_READS = 6
MAX_TOTAL_IMAGE_READS = 12
MIN_BLOCKED_SLEEP_SECONDS = 15
POST_TOOL_WARN_INTERVAL = 10
TAIL_READ_BYTES = 131_072

_SLEEP_RE = re.compile(
    r"^\s*(?:sleep\s+(\d+(?:\.\d+)?)|start-sleep\s+(?:-(?:seconds|s)\s+)?(\d+(?:\.\d+)?))\b",
    re.IGNORECASE,
)
_GIT_BASH_DRIVE_RE = re.compile(r"^/([a-zA-Z])/(.*)$")


def normalize_path(path: str) -> str:
    cleaned = path.strip().strip('"').strip("'").replace("\\", "/")
    m = _GIT_BASH_DRIVE_RE.match(cleaned)
    if m:
        cleaned = f"{m.group(1).lower()}:/{m.group(2)}"
    return cleaned.lower()


def is_image_path(path: str) -> bool:
    return normalize_path(path).endswith(IMAGE_EXTS)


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
            fh.readline()  # discard partial first line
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


def find_polling_sleep(command: str) -> float | None:
    """Return sleep duration in seconds if command contains a top-level polling sleep >= threshold."""
    # Ignore heredoc bodies so writing a script file never triggers a false positive.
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
            return seconds
    return None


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
            "Finish this step, write a <=40-line handoff, and continue in a fresh thread."
        )
    elif ctx >= CONTEXT_SOFT_WARN:
        notes.append(
            f"[cost-guard] Context is {ctx:,} tokens. Offload searches, large logs, and image checks to a subagent; "
            f"plan a handoff before {CONTEXT_HARD_WARN:,}."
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

    if tool_name == "Bash":
        command = str(tool_input.get("command") or "")
        seconds = find_polling_sleep(command)
        if seconds is not None:
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": (
                        f"Blocked polling sleep ({seconds:g}s). Sleeping in Bash burns a cached context read per turn. "
                        "Run the job in the background and wait for completion notifications instead."
                    ),
                }
            }
        return None

    if tool_name == "Read":
        fp = str(tool_input.get("file_path") or "")
        if not fp or not is_image_path(fp):
            return None
        if transcript and is_subagent_transcript(transcript):
            return None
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
                        "Old image bytes stay cached on every later turn. Run visual-check loops in a disposable subagent "
                        "and return text findings, or combine frames into one contact sheet."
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
                        "Delegate visual review to a disposable subagent and return text findings, or compact/hand off first."
                    ),
                }
            }
        if total >= WARN_TOTAL_IMAGE_READS:
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "additionalContext": (
                        f"[cost-guard] {total} images are already cached in this thread. "
                        "Move further screenshot checks to a disposable subagent or a single contact sheet."
                    ),
                }
            }
    return None


def handle_post_tool_use(payload: dict) -> dict | None:
    transcript = str(payload.get("transcript_path") or "")
    if not transcript or is_subagent_transcript(transcript):
        return None
    p = pathlib.Path(transcript)
    # Skip tiny transcripts before doing JSON parsing.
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
                f"[cost-guard] Live context is {ctx:,} tokens (past {CONTEXT_HARD_WARN:,} target). "
                "Finish the current step, write a <=40-line handoff, and start a fresh thread."
            ),
        }
    }


def dispatch(payload: dict) -> dict | None:
    event = str(payload.get("hook_event_name") or "")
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
        # Fail open so hook issues never break an agent session.
        if os.environ.get("CLAUDE_COST_GUARD_DEBUG") == "1":
            raise
    return 0


if __name__ == "__main__":
    sys.exit(main())
