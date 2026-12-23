---
name: implement
description: Only when the user names this skill. Build a spec or tickets to completion.
disable-model-invocation: true
---

# Implement

1. Read the spec and tickets. Restate the goal in one line. Confirm the branch is not the default branch.
2. Turn the goal into checks that pass or fail.
3. Work one ticket at a time, in blocking order. Use the `tdd` skill at the agreed seams.
4. Independent tickets can go to separate subagents, each in its own worktree. Give each the spec pointer and its ticket, not the whole conversation. One owner merges.
5. Run type checks and single test files often. Run the full suite once at the end.
6. Use `prove-it` on the real behaviour.
7. Use `review-diff` in a fresh subagent. Fix proven findings.
8. Commit. Push or open a pull request only when the user asked.

Report what is done, the evidence and what is left.
