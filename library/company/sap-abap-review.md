---
name: sap-abap-review
group: erp-sap-enterprise-systems
description: "Review ABAP code (reports, function modules, enhancements) for correctness, performance, security and ECC compatibility. Pick it when judging custom Z code or a transport."
keywords_th: ["รีวิว ABAP", "ตรวจโค้ด ABAP", "โปรแกรม Z", "ตรวจ transport", "Code Inspector", "ABAP ช้า", "เขียน ABAP ผิด"]
keywords_en: ["ABAP code review", "Code Inspector SCI", "ATC checks", "SELECT in loop", "authority-check", "user exit BAdI", "transport request review"]
related: ["security-code-review", "sap-ecc-analysis", "sql-optimizer"]
---
# sap-abap-review

## When to use
- A Z report or function module is slow and you must find the cause in the source.
- A transport request is about to move from DEV to QA and needs a code review.
- A user exit, BAdI or enhancement spot changes standard behavior and its side effects must be assessed.

## When NOT to use
- A generic non-SAP diff review: use `code-review`.
- A pure vulnerability audit across languages: use `security-code-review`.

## Procedure
1. Obtain the source and transport contents (objects list from E071); confirm the ECC release and ABAP language level (no inline declarations before 7.40).
2. Run or request Code Inspector (SCI) / ATC variants and collect findings; do not assume results.
3. Check database access: SELECT inside LOOP, SELECT *, missing WHERE on key fields, FOR ALL ENTRIES against an empty table (reads all rows), missing MANDT handling in native SQL.
4. Check internal tables: standard tables with READ TABLE lacking BINARY SEARCH or sort, or choose SORTED/HASHED types.
5. Check security: AUTHORITY-CHECK for sensitive objects, dynamic SQL/CALL TRANSACTION injection, hardcoded users or passwords.
6. Check error handling: sy-subrc tested after each call, COMMIT WORK/ROLLBACK placement, BAPI_TRANSACTION_COMMIT, locking via ENQUEUE.
7. Check enhancements for upgrade and modification risk, and naming in the customer namespace (Z/Y).

## Output
A findings table (object, line/include, severity, issue, recommended fix) plus a go/no-go recommendation for the transport and a list of items needing runtime trace (ST05/SAT).

## Verify
- Each finding cites a concrete line or include, not a general pattern.
- Performance claims are backed by a trace (SAT/ST05) or flagged as unmeasured.
- Suggested fixes compile on the stated ECC release and keep the same output for a test case.
