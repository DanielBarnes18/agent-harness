---
name: tdd
description: Test-first loop and rules for good behaviour tests. Use when you build a feature or fix a bug test-first, or when you write, change or judge tests.
---

# Test-driven development

## Agree the seams first

A **seam** is a public boundary where you can observe behaviour. List the seams you will test, with one line on what each catches and misses. Ask the user when the choice is not obvious. Otherwise state it and continue.

## The loop

1. Write one failing test. Run it. Read the failure: it must fail for the expected reason.
2. Write only enough code to pass it.
3. Run it again. Then take the next slice.

Work in vertical slices. Do not write all tests first. Refactor in review, not inside the loop.

## A good test

- Uses the public interface and reads like a requirement.
- Takes the expected value from the requirement or a worked example, not from the code under test.
- Mocks only what you do not own or cannot run: network, clock, randomness, third-party services. Base each mock on recorded responses or documented types.
- Pairs "this never happens" with a case where it does.

Delete or rewrite a test that passes when behaviour is broken, or fails when only internals change.

A bug fix starts with a test that reproduces the bug. For slow suites, use the `fast-tests` skill.
