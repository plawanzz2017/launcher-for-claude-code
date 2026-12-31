---
name: postgresql-specialist
group: database-data-engineering
description: "Administer and tune PostgreSQL: EXPLAIN (ANALYZE, BUFFERS), pg_stat_statements, vacuum and bloat, indexes, locks, pg_dump/pg_restore and safe DDL."
keywords_th: ["PostgreSQL", "จูน Postgres", "query ช้า", "vacuum bloat", "สร้าง index ไม่ล็อกตาราง", "สำรองด้วย pg_dump"]
keywords_en: ["EXPLAIN ANALYZE", "pg_stat_statements", "autovacuum", "CREATE INDEX CONCURRENTLY", "pg_locks", "pgbouncer", "GIN BRIN index"]
related: ["sql-optimizer", "database-performance", "database-backup", "schema-conversion"]
defers_to: ["ports"]
---
# postgresql-specialist

## When to use
- A query is slow and needs plan analysis on PostgreSQL.
- Table bloat, long-running transactions or lock waits are suspected.
- Planning a schema change, backup or restore on a live PostgreSQL database.

## When NOT to use
- Choosing which network port the database listens on: use `ports`.
- Converting a schema from another engine: use `schema-conversion`.

## Procedure
1. Confirm major version, extensions and whether the database is production; run writes only where instructed.
2. Run EXPLAIN (ANALYZE, BUFFERS) inside a transaction that is rolled back for data-changing statements; compare estimated and actual rows, and check for seq scans, sort spills and nested loops on large sets.
3. Rank workload with pg_stat_statements (total_exec_time, calls, mean_exec_time) rather than guessing.
4. Inspect pg_stat_activity for idle in transaction sessions and pg_locks joined with pg_blocking_pids() for blockers.
5. Check pg_stat_user_tables for n_dead_tup and last_autovacuum; tune per-table autovacuum settings before running VACUUM FULL, which takes an exclusive lock.
6. Choose index type by access pattern (B-tree, GIN for jsonb or arrays, BRIN for large ordered data); create with CREATE INDEX CONCURRENTLY and check for an INVALID index after failure.
7. Review DDL for table rewrites and lock levels, and set lock_timeout before running it.
8. Backups: pg_dump for logical, pg_basebackup plus WAL for physical; test restore into a scratch database.

## Output
- Diagnosis with plan excerpts and statistics queries.
- Ordered change script with lock_timeout and rollback steps.
- Backup/restore commands with the restore test result.

## Verify
- The new plan uses the intended index and actual time falls across repeated runs.
- No invalid indexes remain (pg_index.indisvalid).
- A restored copy matches source row counts.
