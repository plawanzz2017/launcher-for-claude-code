---
name: fraud-indicator-analysis
group: finance-accounting-audit
description: "Screen ledgers and payments for fraud red flags using Benford tests, duplicates, round amounts, and journal entry anomalies. Pick for fraud risk review; flags are leads, not proof."
keywords_th: ["ตรวจจับทุจริต", "สัญญาณเตือนการทุจริต", "รายการผิดปกติ", "จ่ายซ้ำ", "ผู้ขายปลอม", "บันทึกบัญชีผิดปกติ"]
keywords_en: ["red flags", "Benford's law", "duplicate payments", "journal entry testing", "ghost vendor", "Beneish M-score", "ISA 240"]
related: ["anomaly-detection", "internal-audit", "general-ledger-analysis", "financial-controls"]
---
# fraud-indicator-analysis

## When to use
- Screening the full AP payment file for duplicates and split invoices below approval limits.
- Running journal entry tests at period-end for manual or unusual postings.
- Reviewing vendor master data against employee data for conflicts of interest.

## When NOT to use
- Generic statistical outlier detection outside finance: use `anomaly-detection`.
- Assessing control design gaps in general: use `financial-controls`.

## Procedure
1. Confirm that the work is authorized, the scope, the period, and who may see results; restrict output to the engagement team.
2. Tie the data to the trial balance before testing.
3. Duplicates: match on vendor + invoice number, vendor + amount + date, and near-matches with fuzzy invoice numbers.
4. Benford first-digit test: expected P(d) = log10(1 + 1/d); compute chi-square or MAD vs observed; only valid for naturally occurring data across several orders of magnitude.
5. Journal entries: weekend or after-hours posts, round amounts, posting by unusual users, rarely used accounts, entries just below approval thresholds.
6. Vendor checks: shared bank account, address, or tax ID with employees; vendors with no purchase orders.
7. Optionally compute Beneish M-score for financial statement manipulation risk; confirm the model coefficients and cutoff before use.
8. Rank flags by risk and list the supporting documents to inspect.

## Output
A flagged-items register with test name, amount, reason, and document reference, plus a summary by test.

## Verify
- Each test population reconciles to the ledger.
- Sampled flags are traced to source documents to estimate the false-positive rate.
- Flags are worded as indicators needing follow-up, not as conclusions of fraud.

## Limits
Flags are not proof of fraud. Investigation, legal action, and HR decisions need qualified investigators and counsel. This is not professional advice.
