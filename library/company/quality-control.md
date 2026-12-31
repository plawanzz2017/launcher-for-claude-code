---
name: quality-control
group: manufacturing-supply-chain
description: "Plan and review inspection, sampling and nonconformance handling for incoming, in-process and final checks. Use when setting QC plans or closing a quality escape."
keywords_th: ["ควบคุมคุณภาพ", "แผนการตรวจสอบ", "สุ่มตรวจ AQL", "ใบแจ้งของไม่ตรงสเปก", "การตรวจรับวัตถุดิบ", "มาตรการแก้ไข CAPA"]
keywords_en: ["inspection plan", "AQL sampling", "nonconformance report", "CAPA", "incoming inspection", "gage R&R"]
related: ["spc-analysis", "defect-analysis", "root-cause-analysis", "tolerance-analysis"]
---
# quality-control

## When to use
- A new part or supplier needs an incoming and in-process inspection plan.
- A customer complaint or quality escape needs containment and a CAPA record.
- Sampling levels must be justified or revised after reject trends change.

## When NOT to use
- Ongoing control charts and capability indices: use `spc-analysis`.
- Dimensional stack-up and fit analysis: use `tolerance-analysis`.

## Procedure
1. Collect drawing, specification, critical-to-quality characteristics, customer requirements and the applicable standard (confirm which, e.g. ISO 9001 clauses or customer-specific rules).
2. Classify characteristics as critical, major or minor and map each to an inspection point.
3. Choose sampling: AQL plan per ISO 2859-1 (lot size, inspection level, Ac/Re numbers) or 100% where risk is critical.
4. Validate the measurement system: gage R&R, calibration status and resolution against the tolerance.
5. Define the check sheet: method, frequency, gage, reaction plan and record retention.
6. For a nonconformance: contain stock (quarantine, sort, notify customer if shipped), record NCR, set disposition.
7. Run root cause and CAPA with owner and due date; define effectiveness check.
8. Estimate inspection cost against escape risk and capacity.

## Output
An inspection and control plan table, NCR/CAPA record, and a sampling justification with assumptions.

## Verify
- Every critical characteristic has a method, gage and reaction plan.
- Gage resolution and R&R are small relative to the tolerance being checked.
- Containment covers all lots between the last good and first bad evidence.
