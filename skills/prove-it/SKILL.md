---
name: prove-it
description: Prove a change works on the real artifact before you report it done. Use after you finish a change, especially UI, API, data or deployment work.
---

# Prove it

1. Name the claim in the words you will report.
2. Run the real thing: the feature, the endpoint, the command, the query. A passing build, a mock or your own summary is not proof.
3. Capture evidence: output, response body, row values, or screenshots.
4. For UI work, take screenshots with headless Playwright, not the user's shared browser. Look at each image before you send it.

   | Change | Screenshots |
   |---|---|
   | Not visible | None |
   | Small visible change | One "after" |
   | Layout change or redesign | Before and after, at phone and desktop widths |

   If the app cannot run, say so. Pack multiple screenshots into one downscaled sheet with `uv run <harness>/scripts/imgpack.py` (use `--prev` to skip unchanged renders). Keep repeated visual-check loops in a short subagent or fresh thread and return text findings, so old screenshots do not stay cached in a long session.
5. If a check fails, question the way you observed before you question the system.

If you will need the same check again, save it as a script. If a project has no scripted way to drive the app, propose a project skill that launches it, drives it and captures evidence.

Report: what you ran, what you saw, and what you did not check.
