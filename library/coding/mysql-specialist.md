---
name: mysql-specialist
group: database-data-engineering
description: "Administer and tune MySQL/MariaDB with InnoDB: EXPLAIN, slow query log, performance_schema, utf8mb4 and collation, sql_mode, locking, online DDL and mysqldump backups."
keywords_th: ["MySQL", "จูน MySQL", "slow query log", "ภาษาไทยเพี้ยน utf8mb4", "แก้ deadlock InnoDB", "สำรองด้วย mysqldump"]
keywords_en: ["InnoDB", "EXPLAIN ANALYZE", "performance_schema", "utf8mb4 collation", "sql_mode strict", "mysqldump single-transaction", "online DDL", "gap lock"]
related: ["sql-optimizer", "database-performance", "database-backup", "schema-conversion"]
---
# mysql-specialist

## When to use
- Queries on MySQL or MariaDB are slow or the server shows lock waits and deadlocks.
- Thai or emoji text is garbled or compared incorrectly because of charset or collation.
- Planning an ALTER TABLE or backup on a live InnoDB database.

## When NOT to use
- Converting MySQL DDL to another engine: use `schema-conversion`.
- Setting up cross-server replication topology: use `database-replication`.

## Procedure
1. Confirm server flavour and version (MySQL 8.0 vs MariaDB differ in features), storage engine and whether the target is production.
2. Check charset and collation at server, database, table and connection level; prefer utf8mb4 and note that legacy utf8 is the 3-byte utf8mb3. Mixed collations cause join and index problems.
3. Review sql_mode; without STRICT_TRANS_TABLES invalid values are silently truncated.
4. Enable or read the slow query log and summarise it; use performance_schema statement digests for the top statements.
5. Run EXPLAIN (and EXPLAIN ANALYZE on 8.0.18+); check type=ALL, Using filesort, Using temporary, and key_len for partial index use.
6. For deadlocks read the LATEST DETECTED DEADLOCK section of SHOW ENGINE INNODB STATUS; consider isolation level and gap locks under REPEATABLE READ.
7. For DDL state the ALGORITHM and LOCK clauses explicitly (INPLACE or INSTANT where supported) so an unsupported request fails rather than copying the table.
8. Back up with mysqldump --single-transaction for InnoDB, and test restore on a scratch instance.

## Output
- Diagnosis with EXPLAIN output and digest excerpts.
- Change script with explicit ALGORITHM/LOCK and rollback steps.
- Backup command and restore test result.

## Verify
- Rows examined fall after the change, over several runs.
- Sample Thai strings round-trip identically.
- A restored copy matches source row counts.
