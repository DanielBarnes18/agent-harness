---
name: writing-for-agents
description: Write or prune skills, AGENTS.md files and other agent instructions. Use when you create or edit any of them, or turn a technique into a skill.
---

# Writing for agents

The goal is the same good process on every run, for the fewest tokens.

## Choose the home first

1. Can a linter, type, test or hook enforce it? Do that. Write no prose.
2. Does it apply to nearly every task? One line in the global rules.
3. Is it one project's fact? That project's `AGENTS.md`.
4. Otherwise it is a skill.

## Invocation

- **Model-invoked** needs a clear trigger, and forgetting it must be costly. Its description costs context on every turn.
- **User-invoked** starts a process, spends many tokens or interrupts. Set `disable-model-invocation: true` and start the description with "Only when the user names this skill."

## Content

- Lead the description with the words the user uses. One trigger per case.
- Write what the model would get wrong without you. Delete what it does anyway.
- Say what to do. Use a "do not" only for a likely, costly mistake.
- End each step with a condition you can check.
- Keep the body short. Move branch-only detail to `references/` and link it with when to read it.
- One home for each fact. Point to it from elsewhere.
- Use exact values and real commands, not adjectives.

## Prove it

Run a real task with and without the skill on the current model. Keep the skill only if the result is better. Add trigger prompts to `evals/triggers.json`.

## A technique you built

State in one sentence the mechanism that makes it work. Keep the real numbers, the traps you hit and a way to verify it. One mechanism per skill.
