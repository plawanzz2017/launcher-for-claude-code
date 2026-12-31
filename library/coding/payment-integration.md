---
name: payment-integration
group: web-development-ui-ux
description: "Integrate online payments: hosted checkout, webhooks, idempotency, refunds, reconciliation and PCI scope. Use when adding card, QR or wallet payment to a web app via a payment provider."
keywords_th: ["ระบบชำระเงิน", "เชื่อมต่อ payment gateway", "webhook ชำระเงิน", "พร้อมเพย์ qr", "บัตรเครดิต", "คืนเงิน refund", "checkout"]
keywords_en: ["payment gateway", "stripe checkout", "webhook signature", "idempotency key", "pci dss", "refund flow", "3d secure"]
related: ["api-integration", "web-api-integration", "secrets-management", "reconciliation"]
---
# payment-integration

## When to use
- Adding checkout or subscription payment to a web app.
- Handling provider webhooks that mark orders as paid, failed or refunded.
- Fixing double charges, missing payment confirmations or mismatched totals.

## When NOT to use
- Matching bank statements to ledger entries: use `reconciliation`.
- Generic third-party API wiring unrelated to money: use `api-integration`.

## Procedure
1. Confirm the provider, supported methods (card, PromptPay QR, wallets) and currencies from its current docs; do not assume.
2. Minimize PCI scope: use the provider's hosted checkout or embedded fields so card numbers never touch your server or logs.
3. Store amounts as integers in minor units (satang for THB) with an ISO currency code; compute totals server-side, never trust client prices.
4. Create payments with an idempotency key tied to the order ID so retries cannot double charge.
5. Treat the webhook, not the browser redirect, as the source of truth: verify the signature on the raw body, check the event timestamp, and process each event ID once.
6. Model order states (pending, paid, failed, refunded) with allowed transitions only; handle out-of-order and duplicate events.
7. Implement refunds and partial refunds through the provider API and record them.

## Output
Integration code, an order state diagram, webhook handler, and a test matrix of success, decline, 3-D Secure, duplicate webhook and refund cases.

## Verify
- Replaying the same webhook twice changes the order once.
- A tampered webhook body fails signature verification.
- Order totals equal provider-reported amounts in minor units for every test case.
