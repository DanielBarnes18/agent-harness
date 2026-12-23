---
name: codebase-design
description: Design modules, types and domain language. Use when you shape an interface, place a seam, restructure code, name a domain concept or write a decision record.
---

# Codebase design

## Words

- **Module**: anything with an interface and an implementation.
- **Interface**: all a caller must know: types, order, errors, config and performance.
- **Deep module**: much behaviour behind a small interface. Prefer it.
- **Seam**: a place where you can change behaviour without editing there. One adapter is only a possible seam. Two adapters make it real.

## Before you write logic

1. Name the core types and data shapes first. Make bad states impossible to write.
2. Put validation and error handling at system edges. Trust types inside.
3. **Deletion test**: if you delete a module and no complexity returns to callers, it earned nothing.
4. For a new interface or interaction with no example in the repo, sketch two or three different designs and compare them.
5. When a new need does not fit, ask how you would design it if the need had been there from the start.

## Shape

- Accept dependencies; do not create them inside.
- Return results rather than mutate.
- Derive state; do not sync copies of it.
- Migrate all callers, then delete the old interface. For a wide change: add the new form, move callers in batches, remove the old form.
- Make commands and jobs safe to run twice.

## Domain language

Keep `GLOSSARY.md` for terms only. When a word is vague or conflicts with the glossary or the code, say so and agree one term.

Write an ADR in `docs/adr/` only when the choice is hard to reverse, surprising without context and a real trade-off.
