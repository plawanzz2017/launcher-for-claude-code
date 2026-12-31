---
name: sales-pipeline
group: sales-marketing-crm
description: "Define and manage sales pipeline stages, exit criteria, conversion and velocity metrics, coverage ratio, and deal hygiene. Pick it for pipeline reviews or CRM stage redesign."
keywords_th: ["ไปป์ไลน์การขาย", "ขั้นตอนการขาย", "อัตราปิดการขาย", "ตรวจสอบดีลค้างท่อ", "คาดการณ์ยอดขาย", "สัดส่วนครอบคลุมเป้า", "ติดตามดีล", "ทบทวนไปป์ไลน์"]
keywords_en: ["pipeline stages", "stage conversion rate", "sales velocity", "pipeline coverage", "deal hygiene", "stalled deals", "win rate", "CRM opportunity"]
related: ["lead-scoring", "sales-forecast", "account-planning", "crm-data-quality"]
---
# sales-pipeline

## When to use
- Redesigning CRM opportunity stages with entry and exit criteria for each.
- Running a weekly pipeline review to find stalled, slipped, or unqualified deals.
- Checking whether pipeline coverage supports next quarter's target.

## When NOT to use
- Statistical revenue forecasting from historical series: use `sales-forecast`.
- Scoring incoming leads before they become opportunities: use `lead-scoring`.

## Procedure
1. Collect inputs: opportunity export with stage history timestamps, amount, owner, close date, source, outcome, and the sales target. State the extract date.
2. Define stages by buyer-verifiable exit criteria (e.g. budget confirmed, decision maker identified), not by seller activity.
3. Clean data: dedupe, remove test records, flag missing amounts, close dates in the past, and deals with no activity in the set number of days.
4. Compute stage-to-stage conversion, win rate = won / (won + lost), average cycle days per stage, and median as well as mean.
5. Sales velocity = (opportunities x average deal value x win rate) / sales cycle length; compute per segment or owner, not just overall.
6. Coverage = open pipeline value / remaining target; compare with the historical coverage needed to hit the target, derived from past quarters rather than a rule of thumb.
7. Flag risk: stage age above 1.5x the median, slipped close dates, single-threaded contacts, and discount-driven slips.
8. Assign next actions and owners per flagged deal, and record the loss reasons taxonomy.

## Output
A pipeline report: stage definitions, metric table (conversion, win rate, cycle, velocity, coverage), flagged-deal list with owner and next step, and data issues found.

## Verify
- Won and lost counts reconcile to the CRM total for the period, and the win-rate denominator excludes open deals.
- Closed-lost and removed deals are not silently dropped from conversion maths.
- The coverage target ratio is derived from the company's own history, with the period named.
