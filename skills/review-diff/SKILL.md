---
name: review-diff
description: Review changes for defects, scope and blast radius. Use before you open or merge a pull request, or when asked to review a branch, commit or uncommitted work.
---

# Review a diff

## Scope

Take the range the user names. Otherwise use the merge base with the default branch, plus uncommitted and untracked files. Stop if the diff is empty.

## Passes

Run two passes in fresh subagents when the host has subagents, so one does not bias the other. Put the shared spec and diff block first in both prompts, and the pass focus last, so sibling passes share prompt-cache hits.

1. **Correctness and blast radius.** Inputs, states and orderings that give a wrong result. Errors that are swallowed or hidden. What can break outside the diff: callers, data shapes, config, migrations, queries, events. A search for callers is not enough.
2. **Spec and standards.** Against the issue or spec: missing behaviour, behaviour nobody asked for, and wrong behaviour. Against the repo's documented rules: unclear names, duplication, needless layers, speculative options, unapproved comments and silenced type or lint errors (`@ts-ignore`, `noqa`, `eslint-disable`). Skip what tooling already enforces.

For Django model or migration changes, also use `django-migrations`. For UI changes, also check the `design` skill.

## Prove findings

Find the one or two facts that the safety of the change depends on. Run code to check them. Label every finding **proven** (you ran it) or **suspected**.

## Report

Most severe first: file and line, the failure scenario, the fix. Say what you did not check. No findings is a valid result. Do not apply fixes unless asked.
