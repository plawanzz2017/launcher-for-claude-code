---
name: research-data-management
group: healthcare-life-sciences
description: "Set up and audit data management for health and life-science research: data management plans, dictionaries, de-identification, versioning. Use when study data must be traceable and shareable."
keywords_th: ["การจัดการข้อมูลวิจัย", "แผนจัดการข้อมูล", "พจนานุกรมข้อมูล", "ข้อมูลผู้ป่วย", "ปกปิดตัวตน", "เก็บข้อมูลวิจัย", "PDPA งานวิจัย"]
keywords_en: ["data management plan", "FAIR principles", "data dictionary", "de-identification", "CDISC SDTM", "REDCap export", "audit trail"]
related: ["data-governance", "dataset-curation", "data-lineage", "pii-redaction"]
---
# research-data-management

## When to use
- A new study needs a data management plan (DMP) before enrolment starts.
- An exported clinical dataset needs a data dictionary, coding checks and a versioned, documented release.
- Data must be shared with collaborators or deposited in a repository after de-identification.

## When NOT to use
- Detecting or masking personal data in free text at scale: use `pii-detection` or `pii-redaction`.
- Company-wide data ownership and policy: use `data-governance`.

## Procedure
1. Inventory the data: sources, collection instruments, identifiers, sensitivity class, and the approved protocol or ethics scope that permits use.
2. Write the DMP: roles, storage location, access list, retention period, backup, and destruction rule (confirm institutional policy).
3. Build the data dictionary: variable name, label, type, units, allowed range, coding list, missing-value codes.
4. Run validation: range and logic checks, duplicate subject IDs, date order (consent before visit), unit consistency.
5. De-identify: remove direct identifiers, generalise dates and rare categories, and check re-identification risk (k-anonymity on quasi-identifiers); confirm the legal standard that applies (Thai PDPA, HIPAA Safe Harbor if US data).
6. Freeze and version: record a dataset version, SHA-256 checksum, change log and who locked it.
7. Map to FAIR criteria and, where regulatory submission is planned, check CDISC SDTM/ADaM needs with the sponsor.

## Output
A DMP, a data dictionary table, a validation findings log, a de-identification record and a versioned dataset manifest with checksums.

## Verify
- Re-run validation on the frozen file and confirm zero unresolved queries.
- Check no direct identifier remains by searching names, national ID patterns, phone numbers and full dates.
- Confirm the checksum of the shared copy matches the manifest.

## Limits
Not legal or ethics advice. Consent scope, data transfer, and retention obligations must be confirmed with the ethics committee, data protection officer and a qualified data manager.
