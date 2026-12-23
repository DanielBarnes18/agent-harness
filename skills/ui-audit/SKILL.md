---
name: ui-audit
description: Only when the user names this skill. Stress test and review a UI for usability, accessibility and visual defects.
disable-model-invocation: true
---

# UI audit

Review what you see in a running browser, not what you read in code. State the scope: screens, flows, widths and states.

1. **First use.** Do the main task as a new user. Note each place where you had to think, guess or go back.
2. **States.** Render every state that can reach each component: empty, loading, partial, error, disabled, success, very large.
3. **Bad data.** Long names, unbroken strings, one item, a thousand items, missing images, long translations, negative and zero values.
4. **Widths.** 320px to wide desktop. Check each project breakpoint and the space between them. Zoom 200%.
5. **Keyboard and screen reader names.** Complete each flow without a mouse.
6. **Motion.** Trigger twice fast, reverse half way, turn on reduced motion.
7. **Stability.** Content must not jump when fonts, images or data arrive.
8. **Heuristics.** Walk `../design/references/ux-laws.md` and `../design/references/anti-slop.md`.

## Report

The five to eight findings with the most harm, each with a screenshot, the harm and the smallest fix. Priority: P0 blocks the task, P1 harms understanding or trust, P2 weakens consistency, P3 polish. Group repeats. Say what you did not check.

Fix only if asked, then capture the same view again. If the user gives a target score, agree anchored criteria first and score from evidence.
