---
name: risk-register
group: hr-legal-administration
description: "Builds and maintains a risk register for HR, legal and admin exposures with likelihood-impact scoring, owners, controls and treatment plans. Use for risk reviews or audit committee reporting."
keywords_th: ["ทะเบียนความเสี่ยง", "ประเมินความเสี่ยง", "ระดับความเสี่ยง", "มาตรการควบคุมความเสี่ยง", "ความเสี่ยงด้านกฎหมาย", "ความเสี่ยงบุคลากร", "แผนจัดการความเสี่ยง"]
keywords_en: ["risk register", "likelihood impact matrix", "residual risk", "risk owner", "control effectiveness", "risk appetite"]
related: ["business-continuity", "compliance-checklist", "internal-audit", "supply-chain-risk"]
---
# risk-register

## When to use
- A legal or HR function must report its top risks (key-person dependency, wage disputes, contract expiry, data breach) to management.
- A new process or restructuring needs its risks recorded before approval.
- An existing register is stale and must be re-scored and cleaned up.

## When NOT to use
- Tracking compliance obligations rather than uncertain events: use `compliance-checklist`.
- Recovery planning after disruption: use `business-continuity`.

## Procedure
1. Agree the scale with the organisation: usually 1-5 for likelihood and 1-5 for impact with defined descriptors; reuse its existing scale and risk appetite if one exists (ISO 31000 is a common reference, confirm what the organisation follows).
2. Elicit risks as cause-event-consequence statements, not vague labels such as 'legal risk'.
3. Assign one risk owner role per risk and a category.
4. Score inherent risk = likelihood x impact, list existing controls, rate control effectiveness, then score residual risk the same way.
5. Map scores to bands (for example low, medium, high) using thresholds from the agreed scale.
6. Define treatments (avoid, reduce, transfer, accept), action owner, due date and the key risk indicator to watch.
7. Set review cadence and escalation rule for risks above appetite.

## Output
A register table: ID, category, risk statement, owner, inherent L/I/score, controls, effectiveness, residual score, treatment, due date, KRI, status; plus a top-five summary and a heat-map grid in text.

## Verify
- Each score equals likelihood times impact and falls in the correct band.
- Residual score is not higher than inherent without an explanation.
- Every high residual risk has an owner, an action and a date.

## Limits
Scoring is judgemental and this output is not professional advice. Legal exposure, insurance and financial impact estimates need review by qualified legal, risk or finance professionals.
