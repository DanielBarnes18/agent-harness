---
name: tickets
description: Only when the user names this skill. Split a spec or plan into tickets.
disable-model-invocation: true
---

# Tickets

1. Each ticket is a thin vertical slice through every layer, with its tests. It can be shown or verified alone.
2. Each fits one fresh context window.
3. Put preparatory refactoring first.
4. For a wide mechanical change: one ticket to add the new form, one per batch of callers, one to remove the old form.
5. Give each ticket a title, the behaviour, acceptance checks and the tickets that block it.

Show the list and agree it before you publish. Publish as GitHub issues, or as files in `docs/specs/`.
