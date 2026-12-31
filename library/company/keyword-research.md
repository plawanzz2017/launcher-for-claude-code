---
name: keyword-research
group: sales-marketing-crm
description: "Discover, cluster, and prioritize search keywords by volume, difficulty, intent, and business value. Pick it to choose what to target before writing or optimizing content."
keywords_th: ["วิจัยคีย์เวิร์ด", "หาคีย์เวิร์ด", "ปริมาณการค้นหา", "จัดกลุ่มคีย์เวิร์ด", "ความยากคีย์เวิร์ด", "คำค้นหาคู่แข่ง", "คีย์เวิร์ดภาษาไทย"]
keywords_en: ["keyword clustering", "search volume", "keyword difficulty", "long-tail keywords", "keyword gap", "search intent mapping", "Search Console queries"]
related: ["seo-content", "seo-optimization", "competitor-analysis", "web-analytics"]
---
# keyword-research

## When to use
- Selecting a topic cluster and pillar page for a new product line.
- Finding keyword gaps versus 3-5 named competitors.
- Re-prioritizing a backlog of target terms using Search Console data.

## When NOT to use
- Writing or editing the article for a chosen keyword: use `seo-content`.
- Site speed, crawling, or indexing fixes: use `seo-optimization`.

## Procedure
1. Fix scope: market, language (Thai, English, or both), product or service lines, and the business goal such as leads or sales.
2. Build seed terms from product names, customer wording in support tickets and sales calls, and existing Search Console queries.
3. Expand using the data sources the user has access to (keyword tool exports, autocomplete, related searches, competitor ranking terms). Name the source and export date; volumes differ between tools.
4. Clean the list: dedupe, normalize spelling variants, remove brand-irrelevant terms, and record Thai variants written in English letters.
5. Label intent per keyword (informational, commercial, transactional, navigational) by checking the live SERP, not by the wording alone.
6. Cluster terms that share the same ranking URLs in the SERP; one cluster maps to one page.
7. Score priority, e.g. (volume x intent-value weight x current-rank gap) / difficulty, with documented weights so results are reproducible.
8. Map each cluster to an existing or new page and a quarter.

## Output
A spreadsheet with keyword, source, volume, difficulty, intent, cluster, target URL, priority score, and a short rationale for the top 20 clusters.

## Verify
- Each keyword appears once and belongs to exactly one cluster with one target URL.
- Intent labels were checked against live results for a sample of terms.
- Volume and difficulty carry their source and date, and the scoring weights are written down.
