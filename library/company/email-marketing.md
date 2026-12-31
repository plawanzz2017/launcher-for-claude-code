---
name: email-marketing
group: sales-marketing-crm
description: "Plan and review email campaigns and automations: segmentation, subject tests, deliverability and consent checks, and open/click/conversion reporting. Pick it for newsletters, drips, and promo sends."
keywords_th: ["อีเมลการตลาด", "จดหมายข่าว", "ส่งอีเมลหาลูกค้า", "อีเมลอัตโนมัติ", "ยกเลิกรับอีเมล", "ทดสอบหัวข้ออีเมล", "แคมเปญอีเมล"]
keywords_en: ["newsletter", "drip campaign", "email automation", "deliverability", "A/B subject line", "unsubscribe compliance", "SPF DKIM DMARC", "welcome series"]
related: ["copywriting", "campaign-planning", "customer-segmentation", "professional-email"]
---
# email-marketing

## When to use
- Designing a 5-email welcome or re-engagement drip with triggers and exit rules.
- Planning a promo send with segment, subject-line A/B test, and send-time logic.
- Diagnosing falling open or click rates or rising bounces and spam complaints.

## When NOT to use
- One-off personal business emails: use `professional-email`.
- Scoring or ranking leads for sales handoff: use `lead-scoring`.

## Procedure
1. Gather inputs: list source, consent record and date, segment fields, last 6 sends' metrics, brand rules, and the ESP in use.
2. Consent check: lawful basis per recipient (PDPA consent for Thai subscribers; GDPR or CAN-SPAM where those audiences apply). Confirm requirements with legal; exclude unconsented contacts.
3. Hygiene: suppress hard bounces, unsubscribes, and long-inactive contacts; confirm SPF, DKIM, and DMARC are set for the sending domain.
4. Segment by behavior or lifecycle stage; record segment size and the exact filter.
5. Build the flow: trigger, delay, content, branch condition, goal, exit. Each email has one CTA.
6. Test design: one variable (subject, preview, or CTA), randomized split, a pre-set winner metric. Treat Apple Mail Privacy Protection as inflating opens, so judge on clicks and conversions.
7. Include a visible unsubscribe link, sender identity, and a plain-text version; test rendering in major clients.
8. Report: delivered rate, click-to-delivered, conversion, unsubscribe rate, complaint rate per send.

## Output
An email plan: segment definitions, flow diagram or table, copy slots with test design, compliance checklist, and a metrics report template.

## Verify
- Every recipient segment traces to a consent record and a suppression pass.
- Test splits are randomized with one variable and a winner metric chosen before sending.
- Metrics use delivered, not sent, as the denominator, and opens are not the sole success measure.
