---
name: fast-tests
description: Keep test suites fast. Use when you add test infrastructure or fixtures, when tests are slow or flaky, or when you set up CI for tests.
---

# Fast tests

Measure first. Use `pytest --durations=25` or the runner's equivalent. Fix the largest cost, then measure again.

Targets unless the project says otherwise: one test file in under 2 seconds; the unit suite in under 60 seconds.

## Any language

- Test most behaviour without a browser or a network.
- Replace sleeps with a controlled clock or a wait on a condition.
- Block real network calls in unit tests.
- Run tests in parallel. A test that fails in parallel shares state: fix that.
- Build the least data each test needs.

## Python and Django

- `pytest-xdist` with `-n auto`; `pytest-django` with `--reuse-db`.
- A fast password hasher in test settings.
- `setUpTestData` or wider-scoped fixtures for read-only data.
- Build objects without saving when the database is not needed.
- `TransactionTestCase` only when you test transaction behaviour.
- `--nomigrations` speeds setup but skips data migrations. Keep one CI job that runs them.

## JavaScript and Svelte

- Vitest in the `node` environment by default. Use a browser environment only for component tests.
- Playwright: run files in parallel, sign in once and reuse the state, create data through the API.

Run the single file while you work. Run the full suite once at the end.
