---
name: measure-performance
description: Measure speed, memory or load honestly. Use before you claim a speed-up or regression, compare tools or libraries, or optimise something slow.
---

# Measure performance

Write the claim you expect to make, and the result that would change your decision.

1. Time the real path on realistic data. Check the machine is not busy.
2. Run several times. Record the spread. A difference smaller than the spread is noise.
3. Name the limiter from a profile, not from reading code. Ask why the result is not twice as good.
4. Tune both sides of a comparison in the same way.
5. Rule out other causes: errors, skipped or cached work, code that never ran, warm-up, a saturated load generator.
6. Profile in a separate run. Profilers slow the work.

Fix the limiter, then measure again with the same script. Report the numbers, run count, spread and limiter. Keep the script if the number matters later.
