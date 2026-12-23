---
name: grill
description: Only when the user names this skill. Interview the user about a plan until every decision is settled.
disable-model-invocation: true
---

# Grill

1. Explore the code and docs first. Finding facts is your job. Decisions belong to the user.
2. Map the decisions as a tree. The frontier is every question you can ask without guessing an earlier answer.
3. Ask the whole frontier in one numbered round. Give your recommended answer for each, worded so that "yes" accepts it.
4. Wait. Recompute the frontier. Repeat.
5. Test the plan with concrete edge cases. Say when the user's words conflict with the glossary or the code.
6. When the frontier is empty, summarise the decisions and ask the user to confirm. Do not build before that.

Record new terms in `GLOSSARY.md` as they settle. Offer an ADR only for a hard-to-reverse trade-off.
