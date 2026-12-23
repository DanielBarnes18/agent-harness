---
name: diagram
description: Draw architecture, flow, sequence, state, data-model and timeline diagrams. Use when a picture explains a structure or process better than prose.
---

# Diagrams

Draw only if the reader learns more than from a paragraph or table.

## Choose the type

| Shows | Type |
|---|---|
| Parts and connections | Architecture |
| Decisions and branches | Flowchart |
| Messages over time between actors | Sequence |
| One thing changing state | State machine |
| Data and relations | Entity relationship |
| Ownership across roles | Swimlane |
| Events over time | Timeline |
| Containment | Nested boxes or tree |

## Rules

- One question per diagram. More than nine nodes usually means two diagrams.
- Each node is a distinct idea. Each line carries information. Label lines with verbs.
- One accent colour, for one or two focal items.
- Flow reads one way: left to right or top to bottom. No crossing lines when you can avoid them.
- Colour is never the only signal.
- Remove until removal loses meaning.

## Format

Markdown documents: Mermaid. Designed output: self-contained HTML with inline SVG that uses the project's `DESIGN.md` tokens.

Render it and look at it. Check overlaps, clipped text and legibility in the themes it will be read in.
