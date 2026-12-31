---
name: proposal-generator
group: document-office-automation
description: "Builds a client proposal from an RFP or brief: compliance matrix, scope, timeline, priced fee table, assumptions and validity. Pick it for bid or quotation documents."
keywords_th: ["ใบเสนอราคา", "เอกสารข้อเสนอ", "ข้อเสนอโครงการ", "ตอบ RFP", "เสนองาน", "ใบเสนอราคาพร้อมขอบเขตงาน"]
keywords_en: ["RFP response", "bid document", "quotation", "statement of work", "compliance matrix", "fee table"]
related: ["sales-proposal", "document-creator", "template-manager", "report-writer"]
---
# proposal-generator

## When to use
- A client sends an RFP or brief and you must produce a formal response with scope, price and timeline.
- An existing quotation must be reworked into a structured proposal with assumptions and exclusions.
- A repeat client needs a new proposal built from last year's winning one.

## When NOT to use
- Pipeline stage tracking or deal-win strategy: use `sales-proposal` or `sales-pipeline`.
- Pure layout fixes on a finished file: use `document-formatting`.

## Procedure
1. List every mandatory requirement in the RFP (submission deadline, page limit, forms, evaluation criteria) and build a compliance matrix: requirement, response section, status.
2. Fix the section order: executive summary, understanding of need, scope and deliverables, approach, timeline with milestones, team, pricing, assumptions and exclusions, terms, validity date.
3. Write the scope as numbered deliverables so each maps to a price line and a milestone.
4. Compute pricing in a table: line total = qty x unit price; subtotal; discount; tax. Confirm with the user the tax rate and whether prices are tax-inclusive. Recompute every total yourself.
5. State the validity period as an absolute date, plus payment terms and change-request handling.
6. Check client name, project title, dates and currency are identical everywhere, including headers, footers and the cover.
7. Export to the requested format and list unresolved placeholders and facts that need human confirmation.

## Output
A formatted proposal file plus a review sheet: compliance matrix, open placeholders, price reconciliation and items needing sign-off.

## Verify
- Every compliance-matrix row points to an existing section and no mandatory item is missing.
- Pricing table totals match the figures quoted in the executive summary.
- Dates, client name and project title are consistent, and no template placeholder text remains.
