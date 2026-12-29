# Cost and quota control for multi-model coding agents

This document explains how this harness stretches token budgets on frontier coding models without downgrading model capability or reasoning depth. It is based on a 7-day audit of 81 real coding sessions across Claude Code, Codex and Antigravity.

## The starting baseline

Over 7 days of heavy multi-agent work on flat-rate subscriptions, API-equivalent usage reached $1,092.17 across 2.39B processed tokens. Prompt caching worked at a 98% hit rate and saved over $10,000 compared to uncached calls. Even with that hit rate, cache reads ($528.93) and cache writes ($256.65) still made up 71.9% of total token value—burning subscription rate-limit quota on redundant context re-reads instead of new work.

| Category | API-equivalent | Share |
|---|---:|---:|
| Cache read | $528.93 | 48.4% |
| Cache write | $256.65 | 23.5% |
| Output | $216.59 | 19.8% |
| Uncached input | $89.99 | 8.2% |

## What the logs actually proved

Instead of guessing, I wrote `scripts/spend.py` to parse raw session transcripts and replay exact turn timestamps. The logs disproved two common assumptions and exposed four real quota drains.

### Common assumptions that were wrong

1. **System prompt and skill prose were not the problem.** The global rules file (`global/AGENTS.md`) and all 15 model-invoked skill descriptions totaled roughly 1,500 tokens combined. Trimming instructions would have saved less than 1%.
2. **Shortening cache TTL from 1 hour to 5 minutes would have doubled cache cost.** Replaying real turn timestamps showed 1-hour TTL cost 225M base-input-equivalent tokens, while 5-minute TTL would have cost 450M. Builds, browser tests and human reviews frequently create 5-to-59-minute gaps, so 1-hour caching paid for itself.

### The four real quota drains

1. **Quadratic context growth in long sessions.** Every turn in a long thread re-reads the entire cached prefix. In Claude Code, 86.0% of cache-read tokens (1.26B of 1.47B) ran above 200K context, and 47.7% ran above 350K (peaking at 966K). Two threads alone used 47% of all Claude Code cache reads. In Codex, four threads ran 289–715 turns near the 244K ceiling and used 52% of all Codex input tokens.
2. **Stale resumes after 1 hour idle.** Just 18 turns that resumed a large Claude Code thread after its 1-hour cache expired caused 17.5% of all cache writes (5.90M tokens, averaging 328K rewritten at 2x input cost).
3. **Images, verbose tool output and polling sleeps trapped in prefixes.** Normal appends drove 77.1% of cache writes. Across 7 days, Claude Code read 2,452 images (reopening single scratchpad files 10–30 times in one thread), ran 276 shell commands returning over 15K characters, ran 204 inline `WebFetch` calls (3.65M chars), and ran 247 polling `sleep` calls (>=15s) inside large contexts. An image read early in a 500-turn thread is written at 2x and re-read hundreds of times.
4. **Frontier threads doing mechanical work.** The flagship Opus model ran 96.8% of Claude Code turns, while subagents ran only 1.0%. Over 10% of turns in the largest Opus threads were pure thread polling and coordination.

## Why prose rules failed

One active repository already had a written rule telling agents to hand off before 150K tokens and avoid reopening images. Agents ignored both rules because they cannot see their own live token count, and default auto-compaction fired far above 150K.

The fix follows one engineering rule: enforce token boundaries with configuration, hooks and small scripts, not prose.

## The controls built into this harness

| Control | Mechanism | What it stops |
|---|---|---|
| Hard context ceiling | `CLAUDE_CODE_DISABLE_1M_CONTEXT=1` and `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=65` (~130K); Codex `model_auto_compact_token_limit=130000` | Threads drifting to 300K–966K tokens where every turn burns 3x–5x more quota |
| Unattended compaction anchor | `SessionStart` (`compact`) hook in `hooks/claude_guard.py`; Codex `compact_prompt` | Auto-compaction forgetting agreed decisions, branch state or plan files during long unattended runs |
| Live context and stale-resume alerts | `UserPromptSubmit` and `PostToolUse` in `hooks/claude_guard.py` | 300K+ full-prefix rewrites after 1 hour idle and silent context growth past 150K (without stopping unattended runs) |
| Tool and data-file output caps | `BASH_MAX_OUTPUT_LENGTH=10000`, `MAX_MCP_OUTPUT_TOKENS=8000`, `ENABLE_TOOL_SEARCH=true`, Codex `tool_output_token_limit=4000`, plus unbounded >64KB data-file `Read` block | Giant logs, JSON dumps and eager tool schemas entering the cached prefix inline |
| Quiet-on-pass command runner | `python scripts/quiet.py -- <cmd>` | Passing test noise and ANSI escape codes filling context while preserving full failure logs on disk |
| Screenshot packing and pixel-diff gate | `uv run scripts/imgpack.py` (contact sheets, <=1280px JPEG, blank-frame check, `--prev` pixel-diff gate, `--diff-crop`) | Reading unchanged screenshots or full-resolution duplicates; cuts vision tokens by 70–85% |
| Image-loop, web-fetch and sleep guards | `PreToolUse` on `Read`, `WebFetch` and `Bash` in `hooks/claude_guard.py` | Repeated screenshot reads, inline multi-page web fetches, and `sleep` polling loops burning cached turns |
| Shared-prefix reviews and subagent defaults | 2-pass shared-prefix `skills/review-diff/SKILL.md`; `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` with explicit frontier override for hard work | Paying 4 separate cache writes per review or spending flagship quota on routine search and log parsing |
| Continuous audit | `python scripts/spend.py --days 7` | Blind optimization; verifies whether changes actually shrink context and cache writes |

## Design principle: push frontier capability without waste

Every control above preserves full frontier capability and high reasoning on hard tasks. Keeping sessions near 80K–130K tokens instead of 300K–966K cuts context rot while multiplying how much real engineering fits inside each subscription quota.

## Applying and verifying

Run `scripts/sync.ps1` to install the rules, skills, config defaults and hooks across Claude Code, Codex and Antigravity. Re-run `python scripts/spend.py --days 7` each week to track four numbers: share of turns above 150K tokens, stale-resume writes, image reads per main thread, and subagent turn share.
