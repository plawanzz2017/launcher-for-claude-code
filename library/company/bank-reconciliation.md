---
name: bank-reconciliation
group: finance-accounting-audit
description: "Reconcile a GL cash account to the bank statement: itemize deposits in transit, outstanding cheques and unbooked bank items, and propose journals. Use at month-end close."
keywords_th: ["กระทบยอดธนาคาร", "งบกระทบยอดเงินฝากธนาคาร", "เช็คค้างจ่าย", "เงินฝากระหว่างทาง", "ยอดบัญชีไม่ตรง statement", "ปิดงวดบัญชีเงินฝาก"]
keywords_en: ["bank rec", "outstanding cheques", "deposits in transit", "statement vs ledger", "cash account tie-out", "NSF item", "reconciling items"]
related: ["reconciliation", "sap-gl-reconciliation", "general-ledger-analysis", "cashflow-management"]
---
# bank-reconciliation

## When to use
- Month-end close: tie the GL cash account to the bank statement closing balance for the same cut-off date.
- The ledger and statement balances differ and the gap must be itemized.
- A controller or auditor asks for a signed reconciliation with aged reconciling items.

## When NOT to use
- Matching two arbitrary ledgers or subledgers: use `reconciliation`.
- Projecting future cash positions: use `cashflow-forecast`.

## Procedure
1. Confirm period end, account (masked number), currency and GL account. Take the statement balance and GL balance at the same cut-off.
2. Start from the prior signed reconciliation and carry forward its open items.
3. Match statement lines to ledger entries by amount, then reference (cheque number, transfer ref), then date. Document any date tolerance used.
4. Classify unmatched items: deposits in transit, outstanding cheques, bank charges or interest not booked, NSF or returned items, unrecorded direct debits or credits, errors on either side.
5. Compute: adjusted bank = statement balance + deposits in transit − outstanding cheques ± bank errors; adjusted book = GL balance ± unbooked bank items ± book errors. The difference must be zero.
6. Draft journals for book-side items only. Never post a journal to fix a bank-side timing item.
7. Age open items. Flag cheques older than the policy stale-date limit (confirm the limit with the company) and deposits in transit not cleared in the next statement.
8. Add preparer, reviewer and date fields for sign-off.

## Output
A reconciliation schedule (workbook table) with statement balance, adjustments, adjusted balances, difference, an itemized list with ages, proposed journal entries, and an exceptions list.

## Verify
- Adjusted bank equals adjusted book to the smallest currency unit.
- The opening balance equals the prior reconciliation's closing balance, and each carried item is cleared or still listed.
- Proposed journals total the book-side items exactly, and the next statement clears the deposits in transit.

## Limits
This output is not accounting or audit advice. A qualified accountant must review and approve journals and the stale-cheque policy. Confirm the applicable reporting framework and internal policy before posting.
