---
name: interrogate
description: Only when the user names this skill. Adversarial review of a change or design by other models.
disable-model-invocation: true
---

# Interrogate

1. State the intent in your own words. Ask if it is not clear.
2. Start two or three reviewers as in [fan-out.md](../arena/fan-out.md), on other providers where possible.
3. Brief: "Break this. Prove each finding by running the real code. Give the command, the output and the output the intent requires. Leave out what you did not run. Style and naming are out of scope. No findings is valid."
4. Rerun each proof yourself. Keep a finding only if the output shows a failure that breaks the intent.
5. Report survivors, most severe first. Do not fix them unless asked.

For a design with no code yet, ask reviewers to probe the existing tree or build a small prototype.
