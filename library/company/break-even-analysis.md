---
name: break-even-analysis
group: spreadsheet-financial-modeling
description: "Finds break-even volume and revenue, margin of safety, and target-profit volume using cost-volume-profit math. Use for pricing, launch, or capacity decisions."
keywords_th: ["จุดคุ้มทุน", "วิเคราะห์จุดคุ้มทุน", "จำนวนขายที่คุ้มทุน", "ส่วนเกินความปลอดภัย", "ต้นทุนคงที่ ผันแปร", "ขายเท่าไรถึงกำไร"]
keywords_en: ["break-even point", "CVP analysis", "margin of safety", "contribution margin ratio", "target profit volume", "fixed cost", "operating leverage"]
related: ["margin-analysis", "costing-analysis", "sensitivity-analysis", "what-if-analysis"]
---
# break-even-analysis

## When to use
- A founder wants to know how many units must be sold per month to cover fixed costs.
- A pricing change is proposed and the new break-even volume must be compared with the old one.
- A manager needs the sales level required to reach a target profit.

## When NOT to use
- Computing unit cost in detail: use `costing-analysis`.
- Broad scenario testing of many variables: use `sensitivity-analysis`.

## Procedure
1. Confirm the period, selling price per unit, and the list of fixed and variable costs; split mixed costs into fixed and variable components and note the method.
2. Compute contribution margin per unit = price - variable cost per unit, and the ratio = contribution margin / price; stop and report if the margin is zero or negative.
3. Break-even units = fixed costs / contribution margin per unit; break-even revenue = fixed costs / contribution margin ratio.
4. Target-profit units = (fixed costs + target profit) / contribution margin per unit; for after-tax targets, divide the profit by (1 - tax rate) first.
5. Margin of safety = (expected sales - break-even sales) / expected sales.
6. For multiple products, use the weighted average contribution margin based on a stated sales mix, and show how a mix change moves break-even.
7. If fixed costs step up at capacity limits, compute break-even per step and check that the result is within capacity.
8. Build a small table of break-even versus price and variable cost changes.

## Output
A CVP sheet with inputs, break-even units and revenue, target-profit volume, margin of safety, a sensitivity table, and a short interpretation with assumptions listed.

## Verify
- At break-even units, revenue minus total cost equals zero.
- At target-profit units, profit equals the target.
- Break-even rises when fixed cost or variable cost rises, and falls when price rises.
