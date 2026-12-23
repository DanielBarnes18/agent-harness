---
name: django-migrations
description: Write and review Django ORM migrations for safe deployment. Use when a change touches models, migrations, schema, indexes, constraints or data backfills.
---

# Django migrations

Old code and new code run against the same database during a deploy. Every migration must keep both working.

## Review

1. Run `makemigrations --check --dry-run`. Then run `sqlmigrate <app> <name>` and **read the SQL**. Review the SQL, not only the Python.
2. Check the database engine and the Django version. The advice below is for PostgreSQL.
3. Estimate the table size and write traffic. State them, or ask.
4. Check each operation in [operations.md](references/operations.md).
5. Apply the migration to a copy with realistic data when the table is large. Time it. Test the reverse.

## Always

- One concern per migration. Keep schema changes and data changes apart.
- Never edit a migration that has run in a shared environment.
- Set a `lock_timeout` for schema changes, so a blocked migration fails and does not queue all traffic behind it.

## Report

For each migration: the SQL locks it takes, whether it rewrites or scans a table, old-code compatibility, reversibility and deploy order. Verdict: **safe**, **safe with a plan** (give the steps) or **unsafe**.

## Make it automatic

If the project has no migration check in CI, propose one: the `makemigrations` check plus a maintained migration linter. Verify that the package is maintained before you add it.
