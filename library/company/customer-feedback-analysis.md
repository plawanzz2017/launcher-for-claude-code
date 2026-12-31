---
name: customer-feedback-analysis
group: sales-marketing-crm
description: "Analyze survey, review and support-ticket feedback: compute NPS or CSAT, code themes, and rank issues by frequency and score impact. Pick it for turning comments into priorities."
keywords_th: ["วิเคราะห์ความคิดเห็นลูกค้า", "คะแนน NPS", "ความพึงพอใจลูกค้า CSAT", "จัดกลุ่มคำร้องเรียน", "รีวิวลูกค้า", "ธีมจากคอมเมนต์", "ลำดับความสำคัญปัญหาลูกค้า"]
keywords_en: ["NPS calculation", "CSAT", "voice of customer", "theme coding", "open-text analysis", "support ticket themes", "review mining", "Cohen's kappa"]
related: ["survey-analysis", "brand-monitoring", "customer-response", "pii-redaction"]
---
# customer-feedback-analysis

## When to use
- Turning a quarter of NPS survey comments into a ranked list of problems.
- Finding the top complaint themes in support tickets or app-store reviews.
- Showing which theme most depresses satisfaction scores for a segment.

## When NOT to use
- Designing a survey or testing statistical significance across groups: use `survey-analysis`.
- Public mentions outside your own channels: use `brand-monitoring`.

## Procedure
1. Confirm sources, period, languages, scale definitions (NPS 0 to 10, CSAT scale) and response count n.
2. Clean: remove duplicates and spam, detect language, and redact personal data before analysis (see `pii-redaction`).
3. NPS = %promoters (9 to 10) - %detractors (0 to 6). Standard error = sqrt((p + d - (p - d)^2) / n), where p and d are the promoter and detractor shares. Report the interval.
4. Build a codebook from a 100-comment sample, then code all comments by keyword rules or a model. Double-code 10 percent by a second pass and report Cohen's kappa, confirming the acceptable target with the user.
5. For each theme compute frequency, sentiment and score impact (mean score with theme - mean score without).
6. Prioritize with frequency x severity x score impact, and keep segment cuts only where n is at least 30.
7. Attach two or three anonymized verbatim quotes with ticket or response IDs to each theme.

## Output
A feedback report: NPS or CSAT with interval, theme table (count, share, sentiment, score impact), prioritized issue list with quotes, and data-limitation notes.

## Verify
- Theme counts sum to total coded comments, with multi-label overlap stated.
- Inter-coder agreement was measured and reported.
- No quote contains names, phone numbers or emails.
