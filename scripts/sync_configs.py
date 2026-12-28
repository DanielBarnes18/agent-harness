"""Non-destructively sync harness cost-control defaults into Claude Code and Codex configs."""

from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

CLAUDE_ENV_DEFAULTS = {
    "CLAUDE_CODE_DISABLE_1M_CONTEXT": "1",
    "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "65",
    "BASH_MAX_OUTPUT_LENGTH": "10000",
    "MAX_MCP_OUTPUT_TOKENS": "8000",
    "CLAUDE_CODE_SUBAGENT_MODEL": "sonnet",
    "ENABLE_TOOL_SEARCH": "true",
}

# Prior harness defaults that sync upgrades automatically without touching user overrides.
CLAUDE_ENV_PRIOR_DEFAULTS = {
    "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": {"70"},
    "BASH_MAX_OUTPUT_LENGTH": {"12000"},
    "MAX_MCP_OUTPUT_TOKENS": {"10000"},
}

CODEX_BEGIN = "# BEGIN harness cost-control"
CODEX_END = "# END harness cost-control"
CODEX_COMPACT_PROMPT = (
    "Preserve the active goal, agreed user decisions, paths to plan/spec/handoff files, "
    "current branch and commit, verified facts, rejected approaches, and the exact next step. "
    "Drop verbose logs, tool output dumps, and superseded drafts."
)
CODEX_BLOCK = (
    f"{CODEX_BEGIN}\n"
    "model_auto_compact_token_limit = 130000\n"
    "model_post_turn_compact_threshold_percent = 65\n"
    "tool_output_token_limit = 4000\n"
    'model_reasoning_effort = "medium"\n'
    'plan_mode_reasoning_effort = "high"\n'
    f'compact_prompt = "{CODEX_COMPACT_PROMPT}"\n'
    f"{CODEX_END}"
)

HOOK_MARKER = "claude_guard.py"


def _hook_entry(matcher: str, command: str) -> dict:
    return {
        "matcher": matcher,
        "hooks": [{"type": "command", "command": command}],
    }


def _is_harness_hook_block(entry: object) -> bool:
    if not isinstance(entry, dict):
        return False
    hooks = entry.get("hooks")
    if not isinstance(hooks, list):
        return False
    return any(isinstance(h, dict) and HOOK_MARKER in str(h.get("command", "")) for h in hooks)


def sync_claude_settings(settings_path: pathlib.Path, repo_root: pathlib.Path = ROOT) -> None:
    """Merge harness env defaults and cost-guard hooks into Claude Code settings.json."""
    settings: dict = {}
    if settings_path.is_file():
        raw = settings_path.read_text(encoding="utf-8").strip()
        if raw:
            loaded = json.loads(raw)
            if isinstance(loaded, dict):
                settings = loaded

    env = settings.get("env")
    if not isinstance(env, dict):
        env = {}
    for key, val in CLAUDE_ENV_DEFAULTS.items():
        if key not in env or env[key] in CLAUDE_ENV_PRIOR_DEFAULTS.get(key, set()):
            env[key] = val
    settings["env"] = env

    guard_script = (repo_root / "hooks" / "claude_guard.py").as_posix()
    command = f'python "{guard_script}"'
    desired = {
        "SessionStart": _hook_entry("compact", command),
        "UserPromptSubmit": _hook_entry("", command),
        "PreToolUse": _hook_entry("Read|Bash|WebFetch|mcp__t3-code__orchestrator_capabilities", command),
        "PostToolUse": _hook_entry("Bash|Read|WebFetch|mcp__.*", command),
    }

    hooks = settings.get("hooks")
    if not isinstance(hooks, dict):
        hooks = {}
    for event_name, block in desired.items():
        existing = hooks.get(event_name)
        if not isinstance(existing, list):
            existing = []
        preserved = [item for item in existing if not _is_harness_hook_block(item)]
        preserved.append(block)
        hooks[event_name] = preserved
    settings["hooks"] = hooks

    settings_path.parent.mkdir(parents=True, exist_ok=True)
    settings_path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")


def sync_codex_config(config_path: pathlib.Path) -> None:
    """Upsert the managed top-level cost-control block in Codex config.toml."""
    existing = config_path.read_text(encoding="utf-8") if config_path.is_file() else ""
    pattern = re.compile(rf"{re.escape(CODEX_BEGIN)}.*?{re.escape(CODEX_END)}\r?\n?", re.DOTALL)
    if pattern.search(existing):
        updated = pattern.sub(CODEX_BLOCK + "\n", existing, count=1)
    elif existing.strip():
        updated = CODEX_BLOCK + "\n\n" + existing.lstrip("\r\n")
    else:
        updated = CODEX_BLOCK + "\n"

    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(updated, encoding="utf-8")


def main() -> int:
    home = pathlib.Path.home()
    claude_path = home / ".claude" / "settings.json"
    codex_path = home / ".codex" / "config.toml"
    sync_claude_settings(claude_path)
    print(f"updated {claude_path}")
    sync_codex_config(codex_path)
    print(f"updated {codex_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
