---
name: literature-review
group: research-knowledge-management
description: "Produces a systematic or structured literature review with PRISMA-style screening, extraction matrix, bias appraisal and thematic synthesis. Pick it for thesis chapters or evidence overviews."
keywords_th: ["ทบทวนวรรณกรรม", "รีวิววรรณกรรม", "บทที่ 2 วิทยานิพนธ์", "คัดกรองงานวิจัย", "สังเคราะห์งานวิจัย", "ตารางสรุปงานวิจัย", "PRISMA"]
keywords_en: ["systematic review", "PRISMA flow diagram", "screening and deduplication", "data extraction matrix", "risk of bias", "thematic synthesis", "scoping review", "research gap"]
related: ["academic-research", "research-synthesis", "citation-management", "medical-literature-review"]
---
# literature-review

## When to use
- A thesis or paper needs a related-work chapter built from a defined body of studies.
- A team needs a transparent, reproducible overview of evidence on one topic.
- A research gap must be shown by mapping what existing studies cover.

## When NOT to use
- Quick fact lookups or news-type questions belong to `web-research`.
- Clinical evidence reviews with medical coding or guidelines belong to `medical-literature-review`.

## Procedure
1. Fix the review type (systematic, scoping or narrative), the question and eligibility criteria before searching.
2. Run searches in the databases the user can access, record strings, dates and counts, and export records with DOIs.
3. Deduplicate (DOI first, then normalized title plus year) and log the number removed.
4. Screen in two stages (title/abstract, full text) and record exclusion reasons; suggest a second reviewer and a kappa check if resources allow.
5. Fill an extraction matrix: citation, design, sample, setting, variables, outcomes, effect sizes, funding, limitations.
6. Appraise quality with a tool that fits the design (confirm the tool, such as RoB 2 for randomized trials, with the user).
7. Synthesize by theme, method or outcome, noting contradictions and publication-bias risk.
8. State research gaps and limits of the review.

## Output
A review text with a PRISMA-style counts diagram, the extraction matrix, a quality appraisal table, the search log, and a reference list.

## Verify
- Counts in the flow diagram add up at every stage.
- Ten randomly picked matrix rows match their source papers.
- Each synthesis statement cites the studies that support it, and none cited study was excluded.
