# Cost control for multi-model coding agents

This document explains how this harness reduces token spend on frontier coding models without lowering output quality. It is based on a 7-day audit of 81 real coding sessions across Claude Code, Codex and Antigravity.

## The starting baseline

Over 7 days of heavy multi-agent work, API-equivalent spend reached $1,092.17 across 2.39B processed tokens. Prompt caching worked at a 98% hit rate and saved over $10,000 compared to uncached calls. Even with that hit rate, cache reads ($528.93) and cache writes ($256.65) still made up 71.9% of total spend.

| Category | Spend | Share |
|---|---:|---:|
| Cache read | $528.93 | 48.4% |
| Cache write | $256.65 | 23.5% |
| Output | $216.59 | 19.8% |
| Uncached input | $89.99 | 8.2% |

## What the logs actually proved

Instead of guessing, I wrote `scripts/spend.py` to parse raw session transcripts and replay exact turn timestamps. The logs disproved two common assumptions and exposed four real cost drivers.

### Common assumptions that were wrong

1. **System prompt and skill prose were not the problem.** The global rules file (`global/AGENTS.md`) and all 15 model-invoked skill descriptions totaled roughly 1,500 tokens combined. Trimming instructions would have saved less than 1% of spend.
2. **Shortening cache TTL from 1 hour to 5 minutes would have doubled cache cost.** Replaying real turn timestamps showed 1-hour TTL cost 224M base-input-equivalent tokens, while 5-minute TTL would have cost 449M. Builds, browser tests and human reviews frequently create 5-to-59-minute gaps, so 1-hour caching paid for itself.

### The four real drivers of cache spend

1. **Quadratic context growth in long sessions.** Every turn in a long thread re-reads the entire cached prefix. In Claude Code, 86.0% of cache-read tokens (1.26B of 1.47B) ran above 200K context, and 47.7% ran above 350K (peaking at 966K). Two threads alone used 47% of all Claude Code cache reads. In Codex, four threads ran 289–715 turns near the 244K ceiling and used 52% of all Codex input tokens.
2. **Stale resumes after 1 hour idle.** Just 18 turns that resumed a large Claude Code thread after its 1-hour cache expired caused 17.7% of all cache writes (5.90M tokens, averaging 328K rewritten at 2x input cost).
3. **Images, large outputs and polling sleeps trapped in prefixes.** Normal appends drove 77.0% of cache writes. Across 7 days, Claude Code read 2,452 images (reopening single scratchpad files 10–30 times in one thread), ran 276 shell commands returning over 15K characters, and ran 247 polling `sleep` calls (>=15s) inside large contexts. An image read early in a 500-turn thread is written at 2x and re-read hundreds of times.
4. **Frontier models doing mechanical work.** The flagship Opus model ran 96.8% of Claude Code turns, while subagents ran only 1.0%. Over 10% of turns in the largest Opus threads were pure thread polling and coordination.

## Why prose rules failed

One active repository already had a written rule telling agents to hand off before 150K tokens and avoid reopening images. Agents ignored both rules because they cannot see their own live token count, and default auto-compaction fired far above 150K.

The fix follows one engineering rule: enforce cost boundaries with configuration and hooks, not prose.

## The controls built into this harness

| Control | Mechanism | What it stops |
|---|---|---|
| Hard context ceiling | `CLAUDE_CODE_DISABLE_1M_CONTEXT=1` and `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=70` in Claude Code; `model_auto_compact_token_limit=140000` in Codex | Threads drifting to 300K–966K tokens where every turn costs 3x–5x more |
| Live context and stale-resume alerts | `hooks/claude_guard.py` (`UserPromptSubmit`, `PostToolUse`) | Silent context growth past 150K and 300K+ full-prefix rewrites after 1 hour idle |
| Tool output caps | `BASH_MAX_OUTPUT_LENGTH=12000`, `MAX_MCP_OUTPUT_TOKENS=10000`, `tool_output_token_limit=4000` | Giant logs and diffs entering the cached prefix inline (full output still saves to disk) |
| Image-loop guardrail | `hooks/claude_guard.py` (`PreToolUse` on `Read`) | Repeated reads of the same screenshot in a main thread; exempts disposable subagents |
| Polling-sleep block | `hooks/claude_guard.py` (`PreToolUse` on `Bash`) | `sleep 45` / `sleep 60` polling loops burning high-context turns |
| Model tiering | `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` plus routing rules in `global/AGENTS.md` | Spending flagship tokens on search, log parsing, visual checks and thread coordination |
| Continuous audit | `python scripts/spend.py --days 7` | Blind optimization; verifies whether changes actually shrink context and cache writes |

## Design principle: keep quality high

None of these controls downgrade the model on hard work. Frontier models still own architecture, complex edits and root-cause debugging. Keeping sessions under 150K tokens also improves output quality by reducing context rot, while cutting the largest cost multiplier in half.

## Applying and verifying

Run `scripts/sync.ps1` to install the rules, skills, config defaults and hooks across Claude Code, Codex and Antigravity. Re-run `python scripts/spend.py --days 7` each week to track four numbers: share of turns above 150K tokens, stale-resume writes, image reads per main thread, and subagent turn share.
