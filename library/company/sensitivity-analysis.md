---
name: sensitivity-analysis
group: spreadsheet-financial-modeling
description: "Measure how model outputs such as NPV, margin or cash react to input changes using one-way and two-way data tables and a tornado ranking. Use to find the drivers that matter most."
keywords_th: ["วิเคราะห์ความอ่อนไหว", "ความไวต่อตัวแปร", "ตารางข้อมูล", "ทอร์นาโด", "ปัจจัยที่กระทบมากสุด", "ปรับค่าสมมติฐาน", "ผลกระทบต่อกำไร"]
keywords_en: ["tornado chart", "data table", "elasticity", "one-way sweep", "two-way grid", "driver ranking", "flex inputs"]
related: ["scenario-modeling", "what-if-analysis", "break-even-analysis"]
---
# sensitivity-analysis

## When to use
- A valuation or profit model needs a ranking of which inputs move NPV, IRR or EBITDA the most.
- A two-way grid is wanted, for example price against volume or WACC against terminal growth.
- A reviewer asks how far an input can move before a decision flips.

## When NOT to use
- Several assumptions must change together as named cases: use `scenario-modeling`.
- Finding the exact volume where profit is zero: use `break-even-analysis`.

## Procedure
1. Confirm with the user: the output cell, the candidate inputs, the flex range (for example plus or minus 10 percent) and the decision threshold.
2. Check that the base model computes correctly and all inputs are single cells with no hard-coded copies.
3. Build a one-way table per input with the Data Table feature (What-If Analysis). The input cell must sit on the same sheet as the table.
4. Compute the swing: output at high minus output at low. Also compute elasticity as percent change in output divided by percent change in input.
5. Sort the inputs by absolute swing and build a tornado chart. Label the base value and the flex range.
6. Build the two-way grid for the top two drivers and apply conditional formatting where the output crosses the threshold.
7. Check the workbook calculation mode, because Automatic except Data Tables leaves stale values until F9 is pressed.

## Output
A Sensitivity sheet with one-way tables, a swing and elasticity ranking, a tornado chart, a two-way grid and a three-line reading of the result.

## Verify
- The centre cell of every table equals the base model output exactly.
- Re-run after F9 and confirm that nothing changes.
- Pick one table point, type that input into the model manually and confirm that the output matches.
