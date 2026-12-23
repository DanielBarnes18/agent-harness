---
name: explain
description: Only when the user names this skill. Explain how code works or why it is that way.
disable-model-invocation: true
---

# Explain

State your reading of the question, then start.

- **How**: trace the real path from input to effect. Give the mental model first, then the parts, then the traps. Show a small diagram when it helps.
- **Why**: read the commits and pull requests that introduced and changed it. Quote what authors wrote. Mark your inferences. Say what the record does not answer.

Use a read-only subagent for wide exploration. Use the reader's words, not internal labels. End with one question that checks the understanding only if the user asked to learn.
