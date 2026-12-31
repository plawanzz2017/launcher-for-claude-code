---
name: accounts-receivable
group: finance-accounting-audit
description: "Review customer receivables: aging, DSO, unapplied cash, credit notes, expected credit loss and AR-to-GL tie-out. Pick it for collections prioritization or close."
keywords_th: ["ลูกหนี้การค้า", "อายุลูกหนี้", "ตามหนี้", "ค่าเผื่อหนี้สงสัยจะสูญ", "รับชำระยังไม่ตัดหนี้", "DSO", "ใบลดหนี้"]
keywords_en: ["AR aging", "DSO calculation", "expected credit loss", "unapplied cash", "collection effectiveness index", "credit memo review", "bad debt provision", "customer statement"]
related: ["working-capital", "cashflow-forecast", "reconciliation", "bank-reconciliation"]
---
# accounts-receivable

## When to use
- Month-end AR aging review and collections prioritization.
- Estimating the allowance for doubtful accounts at period end.
- Cash received does not match open invoices and unapplied items need clearing.

## When NOT to use
- Matching bank statements to the cash book: use `bank-reconciliation`.
- Forecasting future collections as part of liquidity planning: use `cashflow-forecast`.

## Procedure
1. Confirm entity, cut-off date, currency, credit terms and the aging basis (invoice date or due date).
2. Tie the AR subledger to the GL control account before analysis.
3. Build aging buckets (current, 1-30, 31-60, 61-90, 90+ days past due) by customer, and flag concentration above an agreed share of total.
4. Compute DSO = AR / credit sales x days, and CEI = (opening AR + credit sales - closing AR) / (opening AR + credit sales - closing current AR) x 100.
5. Review unapplied cash, on-account receipts, credit notes and disputed items; check cut-off for sales and returns near period end.
6. Estimate expected credit loss with a provision matrix (loss rate per bucket from history, adjusted for forward-looking factors) consistent with TFRS 9 / IFRS 9 simplified approach.
7. Rank collection actions by amount x days overdue x dispute status.

## Output
An aging schedule, KPI table (DSO, CEI), unapplied and disputed items list, a provision calculation with assumptions, and a prioritized collections list.

## Verify
- Subledger total equals the GL control balance, or differences are itemized.
- Bucket totals sum to total AR; provision rates are traceable to historical data.
- Credit notes and unapplied cash are not double counted.

## Limits
Provision judgments, write-offs and legal collection steps need a qualified accountant, auditor or legal counsel; this output is not professional advice.
