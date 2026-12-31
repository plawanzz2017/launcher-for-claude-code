---
name: database-design
group: database-data-engineering
description: "Design relational schemas: entities, keys, normalization to 3NF, data types, constraints and indexes, with documented trade-offs. Pick it when modeling a new database or reworking a schema."
keywords_th: ["ออกแบบฐานข้อมูล", "ออกแบบตาราง", "ER diagram", "normalization", "primary key foreign key", "โครงสร้าง schema", "ออกแบบ index"]
keywords_en: ["schema design", "ERD", "data modeling", "third normal form", "foreign keys", "constraints", "index strategy", "denormalization"]
related: ["schema-conversion", "data-warehouse", "postgresql-specialist", "mssql-specialist"]
---
# database-design

## When to use
- A new application needs a schema built from requirements and sample data.
- An existing schema has duplicated data, missing keys, or ambiguous NULLs and needs restructuring.
- Choosing between normalized OLTP tables and a denormalized reporting layout.

## When NOT to use
- Only moving existing data between systems: use `database-migration`.
- Tuning a slow query on an existing schema: use `sql-optimizer`.

## Procedure
1. Confirm the engine and version (PostgreSQL, SQL Server, MySQL, DB2) because types, identity and constraint features differ.
2. List entities, attributes and business rules from requirements and sample data. Mark each rule as enforceable by the database (key, check, unique) or by the application.
3. Define candidate keys and a primary key per table. Decide natural versus surrogate keys and note why.
4. Normalize: remove repeating groups (1NF), partial dependencies (2NF) and transitive dependencies (3NF). Document each deliberate denormalization with its reason.
5. Choose data types precisely (exact numeric for money, timestamp with time zone policy, text length limits). Decide NOT NULL versus nullable for every column.
6. Add FOREIGN KEY, UNIQUE and CHECK constraints, and set ON DELETE behavior explicitly. Do not default to cascade without approval.
7. Plan indexes from the expected query patterns: foreign key columns, selective filters, covering indexes. Estimate the write cost.
8. Produce DDL and test it against sample rows, including edge cases such as NULLs and duplicates.

## Output
An ERD or table list, DDL script, a data dictionary (column, type, nullability, rule), and a short decision log of trade-offs.

## Verify
- Every table has a primary key and every relationship has a foreign key or a stated reason for none.
- Sample data loads without constraint violations, and bad rows are rejected as intended.
- The main query patterns each map to a usable index or a justified scan.
