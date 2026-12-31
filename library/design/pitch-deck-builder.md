---
name: pitch-deck-builder
group: presentation-visualization
description: "Build an investor pitch deck covering problem, solution, market, traction, unit economics, team and the funding ask. Use when preparing a fundraising or accelerator pitch."
keywords_th: ["ทำ pitch deck", "สไลด์ระดมทุน", "นำเสนอนักลงทุน", "สไลด์สตาร์ทอัพ", "ขนาดตลาด tam sam som", "ใช้เงินระดมทุนทำอะไร"]
keywords_en: ["investor deck", "fundraising slides", "startup pitch", "TAM SAM SOM", "use of funds", "CAC LTV traction"]
related: ["executive-presentation", "slide-generator", "proposal-generator", "sales-proposal"]
---
# pitch-deck-builder

## When to use
- A founder is preparing a seed or Series A deck for investors.
- A team needs a 10-12 slide demo-day or accelerator application pitch.
- An existing pitch must be restructured around traction and unit economics.

## When NOT to use
- The audience is internal management deciding on a budget: use `executive-presentation`.
- The deck sells a product to a client, not equity to investors: use `sales-proposal`.

## Procedure
1. Collect facts from the user: product, customers, revenue or usage metrics, team, raise amount. Mark any missing figure as TO CONFIRM; never fabricate traction or market data.
2. Draft the standard sequence: problem, solution, product, market, business model, traction, go-to-market, competition, team, financials, ask and use of funds.
3. Size the market bottom-up: number of target customers times annual revenue per customer, then state TAM, SAM and SOM with a cited source and year.
4. Present unit economics: CAC, LTV, LTV/CAC, gross margin and CAC payback months; show the formula and inputs.
5. Show traction as a trend chart over time with a clear metric definition, for example MRR and monthly growth rate.
6. Build the ask: amount, runway in months, and a use-of-funds split that sums to 100%.
7. Keep one message per slide with an action title; put detail in an appendix.

## Output
A .pptx pitch deck of about 10-12 slides, an appendix, and a list of figures still to confirm with their sources.

## Verify
- Use-of-funds percentages sum to 100% and the runway matches the burn assumption.
- Market and traction numbers each have a source and date, and are consistent across slides.
- LTV/CAC and payback recompute from the stated inputs.
