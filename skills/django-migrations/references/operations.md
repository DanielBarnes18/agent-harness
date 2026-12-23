# Risky operations and safe forms (PostgreSQL)

| Operation | Risk | Safe form |
|---|---|---|
| `AddIndex` | Blocks writes while it builds | `AddIndexConcurrently` in a migration with `atomic = False` |
| `RemoveIndex` | Takes a strong lock | `RemoveIndexConcurrently`, `atomic = False` |
| Unique constraint | Blocks writes while it builds | Build a unique index concurrently, then `ADD CONSTRAINT ... USING INDEX` through `SeparateDatabaseAndState` |
| New NOT NULL column with `default=` | Django drops the database default, so old code fails on insert | Use `db_default=` (Django 5.0+), or add it nullable first |
| New column with a volatile default (UUID, random, clock) | Rewrites the table | Add nullable, backfill in batches, then constrain |
| Set NOT NULL on an existing column | Scans the table under a lock | Add `CHECK (col IS NOT NULL) NOT VALID`, `VALIDATE CONSTRAINT`, then set NOT NULL, then drop the check |
| New foreign key or check constraint | Scans under a lock | Add `NOT VALID`, validate in a later step |
| Change column type | Can rewrite the table and its indexes | Expand and contract: new column, write both, backfill, switch reads, drop old |
| Rename field or model | Old code breaks | Keep the column name with `db_column` / `db_table`, or expand and contract |
| Remove field | Old code still selects it | Deploy 1: remove use, and remove from Django state only (make the column nullable if needed). Deploy 2: drop the column |
| Remove model | As above, plus foreign keys | Remove references first, then drop in a later deploy |

## Data migrations

- Use `apps.get_model`, not a direct model import.
- Work in batches with a stable key order. Use `atomic = False` for large backfills.
- Make it safe to run twice.
- Give `RunPython` a reverse function, or an explicit `RunPython.noop` with the reason.
- For very large tables, use a management command or background job instead of a migration.
