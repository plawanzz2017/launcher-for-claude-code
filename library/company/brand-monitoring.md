---
name: brand-monitoring
group: sales-marketing-crm
description: "Track brand mentions, sentiment, share of voice and spikes across social, news and reviews in Thai and English. Pick it for reputation tracking and crisis detection."
keywords_th: ["ติดตามกระแสแบรนด์", "วิเคราะห์ความรู้สึกต่อแบรนด์", "เฝ้าระวังภาพลักษณ์แบรนด์", "ส่วนแบ่งการพูดถึง", "โซเชียลลิสเทนนิ่ง", "การพูดถึงแบรนด์พุ่งสูง", "รีวิวแบรนด์ออนไลน์"]
keywords_en: ["social listening", "brand mentions", "share of voice", "sentiment tracking", "reputation monitoring", "crisis spike detection", "net sentiment", "boolean query"]
related: ["customer-feedback-analysis", "competitor-analysis", "trend-monitoring", "social-media-planning"]
---
# brand-monitoring

## When to use
- Reporting weekly mention volume, sentiment and share of voice against named competitors.
- Investigating a sudden spike in negative posts and finding which posts drive it.
- Checking how a campaign launch changed public conversation.

## When NOT to use
- Analyzing your own survey or support-ticket text: use `customer-feedback-analysis`.
- Deep competitor positioning research: use `competitor-analysis`.

## Procedure
1. Confirm brand names, Thai and English spellings, aliases, handles, homonyms to exclude, competitor list, date range, and which data sources are permitted (confirm platform terms and API access first).
2. Write a boolean query with AND, OR, NOT and proximity terms. Test precision on a sample of 100 results and refine until false positives are acceptable.
3. Collect and dedupe by URL or text hash, and separate reposts from original mentions. Flag likely bot accounts.
4. Thai text has no word spaces, so apply a Thai word segmenter before keyword or sentiment work.
5. Score sentiment, then label a random sample of 200 by hand and report agreement or F1. Note sarcasm and mixed-language posts as known weak spots.
6. Compute volume, share of voice = brand mentions / (brand + competitor mentions), and net sentiment = (positive - negative) / total.
7. Detect spikes with a z-score against a 28-day rolling baseline (confirm the threshold) and read the top posts behind each spike.
8. Aggregate results and avoid storing personal profiles beyond what the report needs, in line with PDPA.

## Output
A monitoring report: query definition, volume and sentiment trend, share of voice table, spike log with example posts, and flagged risks with suggested responses.

## Verify
- Query precision on the 100-post sample is stated and acceptable.
- Sentiment accuracy was measured on a hand-labeled sample, not assumed.
- Totals by source add up to the headline mention count after dedupe.
