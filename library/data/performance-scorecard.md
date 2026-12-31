---
name: performance-scorecard
group: business-intelligence-analytics
description: "Design and compute a balanced performance scorecard: KPIs by perspective, targets, weights, normalized scores and RAG status per unit or period. Pick it for structured performance tracking."
keywords_th: ["สกอร์การ์ด", "ประเมินผลงานด้วย KPI", "balanced scorecard", "ตัวชี้วัดผลงาน", "ให้คะแนน KPI", "สถานะแดงเหลืองเขียว"]
keywords_en: ["balanced scorecard", "KPI weighting", "RAG status", "target attainment", "score normalization", "perspective scoring"]
related: ["kpi-design", "dashboard-builder", "executive-reporting", "variance-analysis"]
---
# performance-scorecard

## When to use
- A department, plant or team needs a single view of performance across financial, customer, process and people KPIs.
- Targets and weights must be turned into a comparable score for ranking units.
- An existing scorecard gives conflicting signals and its scoring logic must be audited.

## When NOT to use
- Inventing the KPI set from scratch: use `kpi-design`.
- Interactive filtered views: use `dashboard-builder`.

## Procedure
1. Confirm scope, unit of assessment, period, and the KPI list with formula, source, owner, direction (higher or lower is better) and target.
2. Group KPIs by perspective (for example financial, customer, internal process, learning and growth) and limit to the few that drive decisions.
3. Compute attainment: higher-is-better = actual / target; lower-is-better = target / actual; cap at a stated ceiling (for example 120%) and floor at 0 to avoid one KPI masking others.
4. Apply weights that sum to 100% within each perspective and across perspectives; document who approved them.
5. Aggregate: perspective score = sum of weight * attainment; overall = weighted sum of perspectives.
6. Assign RAG thresholds (for example green at 100% or above, amber 90-99%, red below 90%) as agreed with owners, and show trend versus prior period.
7. Handle missing data explicitly: exclude and reweight, or mark unrated; never treat as zero silently.

## Output
A scorecard table (KPI, actual, target, attainment, weight, score, RAG, trend), perspective and overall scores, and a notes section on definitions and caveats.

## Verify
- Weights sum to 100% at every level and totals recompute.
- Lower-is-better KPIs score in the right direction (spot-check one).
- Changing a cap or threshold shows the ranking change is understood, not accidental.
