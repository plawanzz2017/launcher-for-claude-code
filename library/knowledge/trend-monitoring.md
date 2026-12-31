---
name: trend-monitoring
group: research-knowledge-management
description: "Set up and run recurring monitoring of a topic's signals from defined sources, with change detection and source-quality scoring. Pick it for ongoing watch, not one-off time-series math."
keywords_th: ["ติดตามเทรนด์", "เฝ้าระวังแนวโน้ม", "สแกนสัญญาณ", "ติดตามข่าวอุตสาหกรรม", "รายงานเทรนด์รายเดือน", "ติดตามคู่แข่งและตลาด"]
keywords_en: ["horizon scanning", "signal detection", "trend watch", "alert keywords", "RSS monitoring", "weak signals", "change detection"]
related: ["trend-analysis", "competitive-intelligence", "web-research", "brand-monitoring"]
---
# trend-monitoring

## When to use
- A team wants a monthly digest of developments in a technology, regulation or market.
- You need to define keywords, sources and thresholds so new signals trigger a review.
- A prior watch list must be refreshed to see what changed since the last cycle.

## When NOT to use
- Fitting and interpreting a historical time series: use `trend-analysis`.
- Profiling named competitors in depth: use `competitive-intelligence`.

## Procedure
1. Define the watch question, scope (geography, sector, time window) and decision it supports; list what is explicitly out of scope.
2. Build a source register: name, URL, type (primary/regulator, peer-reviewed, trade press, social), update frequency, access method (RSS, API, manual) and a reliability grade A-D.
3. Write query strings with Boolean operators and synonyms, including Thai and English terms; keep the query version in the register.
4. Collect items with publication date, retrieval date and URL; deduplicate syndicated copies by canonical source.
5. Classify each item as signal, noise or confirmation, and tag it with STEEP category; give weak signals a confidence rating based on number of independent sources.
6. Compare with the previous cycle: new, strengthened, faded; compute item count per theme and note the direction.
7. Flag claims that need verification and mark forecasts as assumptions, not facts.
8. Set the next review date and alert thresholds, such as 3 independent sources within 30 days.

## Output
A dated watch report: source register, signal table (item, source grade, theme, confidence, change vs last cycle), summary of top shifts and an open-questions list, with citations.

## Verify
- Each signal cites at least one dated, retrievable source and its independence is checked.
- The change versus last cycle is based on the same query version.
- Opinion and prediction are labelled apart from reported fact.
