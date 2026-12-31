---
name: investment-appraisal
group: finance-accounting-audit
description: "Evaluate capital projects with NPV, IRR, payback, profitability index and sensitivity to the discount rate. Pick it for go/no-go capex decisions."
keywords_th: ["ประเมินโครงการลงทุน", "มูลค่าปัจจุบันสุทธิ", "อัตราผลตอบแทนภายใน", "ระยะเวลาคืนทุน", "ต้นทุนเงินทุนถัวเฉลี่ย", "ตัดสินใจลงทุนซื้อเครื่องจักร", "วิเคราะห์ความเสี่ยงโครงการ"]
keywords_en: ["capital budgeting", "NPV", "IRR", "payback period", "WACC", "profitability index", "capex decision"]
related: ["sensitivity-analysis", "financial-model-builder", "scenario-modeling"]
---
# investment-appraisal

## When to use
- Deciding whether to buy a machine, open a branch or fund a project based on its cash flows.
- Ranking mutually exclusive or capital-constrained projects.
- Testing how robust a proposal is to the discount rate, sales volume or cost overruns.

## When NOT to use
- Only NPV/IRR calculations on supplied cash flows, with no appraisal framing: use `npv-irr-analysis`.
- Building a full three-statement forecast: use `three-statement-model`.

## Procedure
1. Define the base case, project life, currency, and whether cash flows are real or nominal; keep the discount rate on the same basis.
2. Build incremental after-tax cash flows: investment outlay, working-capital change, operating cash flows, terminal or salvage value. Exclude sunk costs and non-cash financing items. Confirm the tax rate and depreciation rules with a tax adviser.
3. Choose the discount rate from the company's hurdle rate or WACC; record its source. Do not invent one.
4. Compute NPV = Σ CFt ÷ (1 + r)^t. Compute IRR as the rate where NPV = 0, and check for multiple IRRs when the cash flow sign changes more than once.
5. Compute payback and discounted payback, and profitability index = PV of inflows ÷ initial outlay for capital rationing.
6. For unequal lives, use equivalent annual annuity = NPV ÷ annuity factor.
7. Run sensitivity (discount rate, volume, price, capex) and a break-even for each key input, plus best/base/worst scenarios.
8. State the recommendation with the main risks and non-financial factors.

## Output
A cash-flow schedule by year, a metrics table (NPV, IRR, payback, discounted payback, PI), a sensitivity table, and a decision memo with assumptions and sources.

## Verify
- NPV recomputed at the stated IRR is approximately zero.
- Timing convention (year-end or mid-year) and the real/nominal basis are consistent across inflows, outflows and the rate.
- Working-capital recovery and tax effects are included, and sunk costs are excluded.

## Limits
This is not investment, tax or financial advice. Material capital decisions need review by the finance lead and, where relevant, tax and legal advisers. Results depend on forecast assumptions that carry uncertainty.
