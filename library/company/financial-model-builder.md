---
name: financial-model-builder
group: spreadsheet-financial-modeling
description: "Builds a structured, assumption-driven financial model with timeline, calculations, outputs, and checks. Use when creating a forecast or valuation model from scratch."
keywords_th: ["สร้างแบบจำลองทางการเงิน", "โมเดลการเงิน", "ประมาณการทางการเงิน", "ตั้งสมมติฐาน", "โมเดล Excel", "ประเมินมูลค่ากิจการ"]
keywords_en: ["financial model", "assumptions sheet", "forecast model", "NPV IRR", "model structure", "scenario switch", "DCF"]
related: ["three-statement-model", "scenario-modeling", "sensitivity-analysis"]
---
# financial-model-builder

## When to use
- A startup needs a 5-year revenue and cost forecast to support a funding discussion.
- A project team needs a model that returns NPV and IRR for an investment decision.
- An existing ad hoc spreadsheet must be rebuilt into a clean, auditable structure.

## When NOT to use
- Full linked income statement, balance sheet, and cash flow: use `three-statement-model`.
- Only reviewing an existing workbook for errors: use `spreadsheet-validator`.

## Procedure
1. Confirm purpose, horizon, period granularity (monthly, quarterly, annual), currency, and units; record anything unconfirmed as an open item.
2. Separate sheets: Inputs/Assumptions, Calculations, Outputs, Checks. Every assumption lives in exactly one cell with a source note.
3. Build one timeline row shared by all sheets, with consistent period flags and no per-sheet date logic.
4. Write drivers first (volume x price, growth rates, cost ratios), then derived lines; never type constants inside formulas.
5. Add a scenario selector (base, upside, downside) using INDEX/CHOOSE on the inputs sheet.
6. Compute outputs such as NPV with the discount rate and IRR on the cash flow row; state the timing convention (end of period or mid-period).
7. Add check cells: totals reconcile, sign conventions hold, no negative cash unless intended; aggregate into one master check.
8. Mark inputs and formulas with a consistent colour convention and document it on a cover sheet.

## Output
A workbook with cover/notes, assumptions, calculation, output, and checks sheets, plus a short summary of key results and the assumptions that drive them most.

## Verify
- Change one input and confirm outputs move in the expected direction and all checks stay at zero.
- Recompute NPV or IRR independently for a small slice of periods and compare.
- Search for numeric constants inside formulas on the calculation sheet; there should be none.
