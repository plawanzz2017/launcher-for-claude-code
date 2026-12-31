---
name: consolidation-support
group: finance-accounting-audit
description: "Support group consolidation: intercompany eliminations, investment-equity elimination, FX translation, NCI and a reconciled consolidated trial balance. Use at period-end group close."
keywords_th: ["งบการเงินรวม", "ตัดรายการระหว่างกัน", "รวมงบกลุ่มบริษัท", "ตัดเงินลงทุนกับทุน", "แปลงค่าเงินงบการเงิน", "ส่วนได้เสียที่ไม่มีอำนาจควบคุม"]
keywords_en: ["group consolidation", "intercompany elimination", "NCI", "goodwill", "currency translation adjustment", "unrealized profit in inventory", "consolidated trial balance"]
related: ["financial-reporting", "reconciliation", "general-ledger-analysis", "financial-controls"]
---
# consolidation-support

## When to use
- Building a consolidated trial balance from several entity trial balances at period-end.
- Matching intercompany receivables/payables and sales/purchases and resolving differences.
- Preparing elimination journals for investment vs equity, NCI and unrealized profit.

## When NOT to use
- Producing the final statements and notes from a finished trial balance: use `financial-reporting`.
- Single-entity ledger tie-outs: use `reconciliation`.

## Procedure
1. Confirm the reporting framework (e.g., IFRS 10 or the local equivalent), group structure, ownership percentages, reporting currency and period.
2. Check each entity trial balance sums to zero and uses a mapped group chart of accounts; list unmapped accounts.
3. Translate foreign entities: balance sheet at closing rate, P&L at average rate (confirm policy), difference to the translation reserve in equity.
4. Match intercompany balances pairwise by counterparty; document differences by cause (timing, FX, error) and agree adjustments with entities.
5. Eliminate investment against subsidiary equity at acquisition; compute goodwill = consideration + NCI - net identifiable assets (confirm measurement basis).
6. Compute NCI share of profit and equity = NCI % x subsidiary net assets/profit.
7. Eliminate unrealized intragroup profit in inventory = margin % x inventory still held at period-end, adjusting for tax effect if policy requires.

## Output
Consolidation workbook: entity TBs, mapping, elimination journals with references, consolidated TB, intercompany matrix, and an open-items list.

## Verify
- Consolidated debits equal credits and every elimination journal balances.
- Intercompany matrix nets to zero after eliminations.
- Consolidated equity roll-forward agrees to prior period plus profit, OCI and movements.

## Limits
Not accounting or audit advice. Control assessment, goodwill impairment, and framework judgements need a qualified accountant and auditor review.
