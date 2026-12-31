---
name: audit-sampling
group: finance-accounting-audit
description: "Design and evaluate audit samples: attribute and monetary unit sampling, sample size, selection, and projection of misstatements. Pick when testing a population by sample."
keywords_th: ["สุ่มตัวอย่างการตรวจสอบ", "ขนาดตัวอย่าง", "ความผิดพลาดที่ยอมรับได้", "สุ่มตามหน่วยเงิน", "ประมาณการข้อผิดพลาด", "ระดับความเชื่อมั่น"]
keywords_en: ["monetary unit sampling", "attribute sampling", "tolerable misstatement", "sample size", "projected misstatement", "stratification", "ISA 530"]
related: ["internal-audit", "statistical-analysis", "data-validation", "fraud-indicator-analysis"]
---
# audit-sampling

## When to use
- Selecting invoices or journal entries for substantive testing from a large population.
- Testing control operation with an attribute sample and a tolerable deviation rate.
- Projecting sample errors to the population and concluding.

## When NOT to use
- Planning the overall audit and writing findings: use `internal-audit`.
- Searching a full population for unusual items without sampling: use `anomaly-detection`.

## Procedure
1. Define the objective, population, sampling unit, and period; confirm the population total ties to the ledger.
2. Confirm parameters with the user or methodology: confidence level, tolerable misstatement (or deviation rate), and expected misstatement; reference ISA 530 or the local equivalent.
3. Compute size. For monetary unit sampling: n = (population value x reliability factor) / (tolerable - expected x expansion factor); factors come from the firm's table and must be confirmed.
4. Pull items above the sampling interval (population value / n) as 100% tested; sample the rest by systematic selection with a random start, and record the seed.
5. Test each item against defined attributes, with evidence references.
6. Project: for MUS, sum tainting x interval for errors plus the allowance for sampling risk; for attribute tests, compare the sample deviation rate against the tolerable rate.
7. Investigate the cause of errors and conclude on the population.

## Output
A sampling plan, selection list with seed, test results, projected misstatement, and a conclusion statement.

## Verify
- Selected items sum plus the untested remainder equals the population total.
- The random seed and interval reproduce the same selection.
- Projected misstatement is compared with tolerable misstatement, not with the sample error alone.

## Limits
Sampling parameters and conclusions require judgment by a qualified auditor. This output is not an audit opinion or professional advice.
