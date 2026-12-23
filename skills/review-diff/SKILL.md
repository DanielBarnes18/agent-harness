---
name: review-diff
description: Review changes for defects, scope and blast radius. Use before you open or merge a pull request, or when asked to review a branch, commit or uncommitted work.
---

# Review a diff

## Scope

Take the range the user names. Otherwise use the merge base with the default branch, plus uncommitted and untracked files. Stop if the diff is empty.

## Passes

Run each pass in a fresh subagent when the host has subagents, so one does not bias another.

1. **Correctness.** Inputs, states and orderings that give a wrong result. Errors that are swallowed or hidden.
2. **Spec.** Against the issue or spec: missing behaviour, behaviour nobody asked for, and wrong behaviour.
3. **Standards.** Against the repo's documented rules. Then: unclear names, duplication, needless layers, speculative options. Comments that are not an external constraint, public API documentation or a licence. Type or lint errors that are silenced (`@ts-ignore`, `noqa`, `eslint-disable`) and not fixed. Skip what tooling already enforces.
4. **Blast radius.** What can break outside the diff: callers, data shapes, config, migrations, queries, events. A search for callers is not enough.

For Django model or migration changes, also use `django-migrations`. For UI changes, also check the `design` skill.

## Prove findings

Find the one or two facts that the safety of the change depends on. Run code to check them. Label every finding **proven** (you ran it) or **suspected**.

## Report

Most severe first: file and line, the failure scenario, the fix. Say what you did not check. No findings is a valid result. Do not apply fixes unless asked.
