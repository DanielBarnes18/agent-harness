---
name: debugging
description: Root-cause loop for hard bugs, flaky tests and regressions. Use when something fails, throws or is slow and the cause is not obvious, or when a first fix did not work.
---

# Debugging

Redact secrets in every command and log you show.

## 1. Build a red signal

Make one command that fails on this exact bug. Run it and show the result. Do not form theories before this exists.

Options, in order: a failing test; an HTTP or CLI script; a headless browser script; a replay of a captured request; a small harness around one function; a loop over random inputs; `git bisect run`; a comparison of old and new versions.

Make it fast and deterministic. Pin time and seeds. For a flaky bug, loop and stress it until it fails often.

If you cannot build one, stop. Say what you tried and what access or artifact you need.

## 2. Minimise

Cut inputs, code paths and config one at a time. Keep only what the failure needs.

## 3. Hypothesise

Write three to five ranked causes. Each must predict something you can observe. Test one variable at a time. Tag temporary logs with a unique prefix so you can remove them.

## 4. Fix

- Turn the minimal case into a test. Watch it fail, then fix the root cause.
- If two fixes on the same premise failed, the premise is wrong. Write it down and test it.
- Search for the same fault elsewhere.

## 5. Close

Run the original command again. Remove temporary logs. State the cause in one sentence in the commit. If a cheap, permanent signal would have shown it sooner, propose it.
