---
name: decision-support
group: business-intelligence-analytics
description: "Structure a business decision: options, criteria, quantified impact, risks and a recommendation with traceable data. Pick it when leadership must choose between alternatives."
keywords_th: ["สนับสนุนการตัดสินใจ", "เปรียบเทียบทางเลือก", "ประเมินตัวเลือก", "ข้อเสนอแนะเชิงธุรกิจ", "ตารางให้คะแนน", "วิเคราะห์ความเสี่ยง"]
keywords_en: ["options analysis", "decision matrix", "weighted scoring", "expected value", "recommendation memo", "trade-off analysis"]
related: ["scenario-modeling", "what-if-analysis", "sensitivity-analysis", "decision-log"]
---
# decision-support

## When to use
- Management must choose between two or more options (vendor, pricing, site, investment) and wants evidence behind the pick.
- A proposal needs quantified benefit, cost and risk before approval.
- A past decision must be documented with its assumptions so it can be reviewed later.

## When NOT to use
- Pure parameter flexing of one model: use `what-if-analysis`.
- Recording the final outcome only: use `decision-log`.

## Procedure
1. State the decision, owner, deadline, constraints (budget, regulation, capacity) and the do-nothing baseline.
2. List mutually exclusive options and agree success criteria with stakeholders before scoring.
3. Quantify each option on the same basis: incremental cash flow, cost, time to value; compute NPV = sum of CF_t / (1 + r)^t where money is involved and state the discount rate source.
4. Score non-financial criteria in a weighted matrix (weights sum to 100%); keep weights fixed before seeing the totals.
5. Add risk: probability times impact for the top risks, expected value per option, and a mitigation for each.
6. Test robustness: change the top three assumptions and weights and see whether the ranking flips.
7. Recommend one option with conditions and triggers for revisiting; list data gaps and who closes them.

## Output
A decision brief: problem statement, option comparison table (cost, benefit, NPV, score, risks), sensitivity result, recommendation, assumptions register, and next steps with owners.

## Verify
- Every figure in the comparison traces to a named source or an explicitly labelled assumption.
- The baseline option is included and the arithmetic of NPV or scores recomputes.
- The recommendation holds, or the flip point is stated, under the sensitivity test.
