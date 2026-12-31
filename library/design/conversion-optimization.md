---
name: conversion-optimization
group: web-development-ui-ux
description: "Raise sign-up, checkout or lead conversion on web pages using funnel analysis, hypotheses, A/B tests and UX fixes. Pick it when a measured step loses too many users."
keywords_th: ["เพิ่มอัตราการแปลง", "ปรับหน้า landing page", "ทดสอบ A/B", "ลดการทิ้งตะกร้า", "ปรับปุ่ม CTA", "ปรับฟอร์มสมัคร", "วิเคราะห์ funnel", "เพิ่มยอดสมัคร"]
keywords_en: ["CRO", "A/B test", "sample size", "landing page", "CTA copy", "cart abandonment", "statistical significance", "form friction"]
related: ["conversion-analysis", "web-analytics", "usability-testing", "ux-research"]
---
# conversion-optimization

## When to use
- A landing page, signup form or checkout shows a large drop-off at one step.
- You must design and run an A/B test on a headline, CTA or form layout.
- Stakeholders want a prioritized list of conversion fixes backed by evidence.

## When NOT to use
- Only reading historical conversion numbers without proposing changes: use `conversion-analysis`.
- Setting up the tracking itself: use `web-analytics`.

## Procedure
1. Define the primary conversion, the guardrail metrics (refund rate, error rate, page speed) and the baseline rate over at least one full business cycle.
2. Locate the leak: funnel step drop-off, segment by device, traffic source and new versus returning users. Check for tracking bugs before blaming design.
3. Gather qualitative evidence: session recordings, form-field abandonment, support tickets, and a few user interviews or tests.
4. Write each hypothesis as: because evidence X, changing Y will move metric Z for segment S. Score with ICE or PIE and test the top one first.
5. Compute sample size before launch from baseline rate, minimum detectable effect, alpha 0.05 and power 0.8 using a two-proportion calculation; fix the run length in whole weeks.
6. Randomize at user level, avoid peeking and stopping early, and run an A/A or sample-ratio-mismatch check on the split.
7. Analyze with a confidence interval, not only a p-value; check segments but treat them as exploratory, and correct for multiple comparisons.
8. Ship the winner, record the result and the learning, including inconclusive tests.

## Output
- Funnel diagnosis with numbers.
- Test plan: hypothesis, variants, metric, sample size, duration.
- Result readout with interval, decision and rollout note.

## Verify
- Sample ratio between variants matches the planned split.
- Tracked conversions reconcile with backend records for the test window.
- Guardrail metrics did not worsen beyond the agreed limit.
