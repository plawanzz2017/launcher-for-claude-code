---
name: data-cleansing
group: database-data-engineering
description: "Correct, standardize and deduplicate dirty records with documented rules, keeping the original values and a change log. Pick it when profiling or validation found bad values to fix."
keywords_th: ["ทำความสะอาดข้อมูล", "ล้างข้อมูล", "ข้อมูลซ้ำ", "แก้ข้อมูลผิด", "จัดรูปแบบข้อมูล", "รวมระเบียนซ้ำ", "ลบช่องว่าง"]
keywords_en: ["deduplication", "standardization", "fuzzy matching", "trim whitespace", "normalize dates", "survivorship rules", "golden record", "outlier handling"]
related: ["data-profiling", "data-validation", "spreadsheet-cleaner", "crm-data-quality"]
---
# data-cleansing

## When to use
- Standardizing mixed date formats, casing, phone numbers, Thai and English name variants and code values before a load.
- Merging duplicate customer or material records with survivorship rules.
- Handling placeholder values such as 'N/A', '-', 0 and 9999-12-31 that really mean NULL.

## When NOT to use
- Measuring how bad the data is before deciding rules: use `data-profiling`.
- Checking whether the final data meets the spec: use `data-validation`.

## Procedure
1. Start from a profiling result or issue list. Work on a copy or a staging table, never in place on the source.
2. Keep the original column next to the cleaned one (`col_raw`, `col_clean`) and add `clean_rule_id` and `cleaned_at`.
3. Apply deterministic fixes first: `TRIM`, collapse repeated spaces, Unicode normalization (NFC), fix Thai combining characters, uniform case, and convert strings to proper types with explicit format masks.
4. Convert placeholders to NULL through a documented list, not a guess. Decide per column whether NULL is allowed.
5. Deduplicate: define the match key (exact on normalized fields; fuzzy via Levenshtein or Jaro-Winkler with a threshold). Send borderline pairs to manual review instead of auto-merging.
6. Set survivorship rules (most recent, most complete, trusted source) and keep a map from the merged ID to the surviving ID.
7. Treat outliers by rule (IQR or domain limits). Flag first, change only with approval.
8. Log every rule with the number of rows affected.

## Output
Cleansed dataset or staging table, a rules log (rule, rows changed, before and after examples), and a duplicate merge map.

## Verify
- Row count before minus merged duplicates equals row count after.
- Raw columns are untouched, and every changed row traces to a rule ID.
- Re-running validation shows fewer failures and no new ones.
