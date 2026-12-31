---
name: data-warehouse
group: database-data-engineering
description: "Design and load a dimensional data warehouse (Kimball star schema): grain, facts, conformed dimensions, SCD Type 2, surrogate keys and reconciliation to source."
keywords_th: ["คลังข้อมูล", "star schema", "ตาราง fact", "ตาราง dimension", "โหลดข้อมูลเข้า DWH", "ประวัติข้อมูลเปลี่ยนแปลง"]
keywords_en: ["Kimball", "star schema", "slowly changing dimension", "fact table grain", "surrogate key", "conformed dimension", "DWH load"]
related: ["etl-pipeline", "elt-pipeline", "database-design", "data-lakehouse"]
---
# data-warehouse

## When to use
- Modelling sales, inventory or cost data into facts and dimensions for reporting.
- Adding history tracking (SCD Type 2) to a customer or product dimension.
- Debugging a fact table whose totals disagree with the source system.

## When NOT to use
- Open-format lake storage with Delta or Iceberg tables: use `data-lakehouse`.
- Building the dashboards on top of the warehouse: use `dashboard-builder`.

## Procedure
1. Pick the business process, then state the grain in one sentence (e.g. one row per order line per day).
2. List dimensions at that grain and reuse conformed dimensions across facts.
3. Classify measures as additive, semi-additive (balances) or non-additive (ratios); store the components of ratios, not the ratio.
4. Create surrogate integer keys; keep the natural key as an attribute. Add an unknown member (-1) for missing lookups.
5. For SCD Type 2 add valid_from, valid_to and is_current; close the old row and insert the new one in one transaction.
6. Load dimensions before facts; handle late-arriving dimension rows by inserting an inferred member and updating it later.
7. Make loads idempotent (MERGE or delete-and-insert by batch id) and log batch id, row counts and rejects.

## Output
- DDL for fact and dimension tables.
- Load SQL/ETL steps with the batch log table.
- Bus matrix and a reconciliation report against the source.

## Verify
- The grain columns are unique in the fact table (a GROUP BY ... HAVING COUNT(*)>1 query returns zero rows).
- No fact row has an orphan surrogate key; each business key has at most one is_current=true row.
- SUM of each measure per period equals the source total.
