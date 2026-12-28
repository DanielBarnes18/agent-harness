---
name: handoff
description: Only when the user names this skill. Write a handoff so another agent or model can continue.
disable-model-invocation: true
---

# Handoff

Write to the OS temporary folder, not the repo. Keep the handoff under 40 lines. Include:

1. Date and time, and a warning to check current state before acting.
2. Goal and definition of done.
3. State: done, not done, and what was verified.
4. Decisions, with reasons, and approaches that failed.
5. Pointers to specs, commits and pull requests. Do not copy their content.
6. Skills to use and the next action.

Remove secrets and personal data. In T3 Code, start or hand off a thread only when the user asked for one.
