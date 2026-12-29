# agent-harness

One set of rules and skills for Claude Code, Codex and Antigravity, used through T3 Code.

## Install

```powershell
powershell -ExecutionPolicy Bypass -File scripts\sync.ps1
```

This links each skill into `~/.claude/skills`, `~/.agents/skills` and `~/.gemini/config/skills`, writes the global instruction file for each agent, and merges cost-control defaults and hooks into `~/.claude/settings.json` and `~/.codex/config.toml`. Run it again after you add, remove or rename a skill, or edit `global/AGENTS.md`. Edits inside a skill need no sync. Start a new session to pick up changes.

MCP servers are set in T3 Code. `mcp/servers.json` records them.

In a new project, copy `templates/AGENTS.md`. Do not add a `CLAUDE.md` unless you need one: it stops Claude Code from reading `AGENTS.md`.

## Skills

**The model picks these:** tdd, debugging, review-diff, codebase-design, prove-it, research, measure-performance, fast-tests, django-migrations, svelte, design, motion, diagram, writing, writing-for-agents.

**You start these:** grill, spec, tickets, implement, arena, interrogate, ui-audit, prototype, explain, catch-up, handoff, retro.

Claude Code: `/name`. Codex: `$name`. Antigravity also hides these from the model; how to start one there is not yet confirmed.

## Protect a repository

```powershell
powershell -ExecutionPolicy Bypass -File D:\harness\scripts\protect.ps1 -Repo . -Checks check
```

This adds git hooks (secret scan with `gitleaks`, no direct push to `main`) and GitHub branch rules. The hooks stop accidents. An agent can skip them, and your `gh` login can change the branch rules.

## Maintain

| Command | Purpose |
|---|---|
| `python scripts/check.py` | Structure, links and size limits |
| `python scripts/usage.py` | Which skills you use |
| `python scripts/spend.py` | Audit cache reads, context size and tool bloat |
| `python scripts/quiet.py -- <cmd>` | Silent on pass, concise ANSI-free tail on failure |
| `uv run scripts/imgpack.py` | Pack, downscale and pixel-diff screenshots before viewing |
| `python scripts/eval_triggers.py` | Whether the right skill fires (uses quota) |
| `python scripts/upstream.py` | What changed in the source repos |

The loop: note friction in `inbox/`, run the `retro` skill, approve changes, check, commit. On a new model, run the trigger checks and delete what no longer helps. `docs/inventory.md` records what was considered and why. `docs/cost-control.md` explains how this harness controls token spend.

## Sources

See `sources.toml` and `THIRD_PARTY_NOTICES.md`. Design and usability ideas also draw on Laws of UX, Refactoring UI, Don't Make Me Think, The Design of Everyday Things, Microinteractions, Lean UX and Apple's Human Interface Guidelines, restated in our own words.
