---
name: spec
description: Only when the user names this skill. Turn the conversation into a spec.
disable-model-invocation: true
---

# Spec

Do not interview again. Use what was agreed. Read the code enough to be accurate.

Agree the test seams with the user before you write. Prefer existing, high seams.

## Sections

1. **Problem**, from the user's view.
2. **Solution**, from the user's view.
3. **Behaviour**: numbered, testable statements, including errors, empty and loading states.
4. **Decisions**: modules, interfaces, data, contracts. No file paths. Code only where it states a decision exactly.
5. **Testing**: seams and what must be proven.
6. **Out of scope**.

Save it as a GitHub issue when the repo has a remote and the user agrees. Otherwise save it in `docs/specs/`.
