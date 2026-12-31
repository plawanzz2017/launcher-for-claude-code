---
name: medical-literature-review
group: healthcare-life-sciences
description: "Runs a structured, traceable review of medical literature: PICO question, search strategy, study appraisal and evidence-graded summary. Use for educational or research evidence synthesis, not patient advice."
keywords_th: ["ทบทวนวรรณกรรมทางการแพทย์", "สืบค้นงานวิจัยทางการแพทย์", "สรุปหลักฐานทางการแพทย์", "คำถาม PICO", "วิเคราะห์งานวิจัยคลินิก", "การทบทวนอย่างเป็นระบบ", "ประเมินคุณภาพงานวิจัย"]
keywords_en: ["systematic review", "PICO question", "PRISMA", "GRADE evidence", "risk of bias", "PubMed search strategy", "meta-analysis screening"]
related: ["literature-review", "evidence-grading", "source-verification", "research-synthesis"]
---
# medical-literature-review

## When to use
- A student needs a PRISMA-style summary of trials on a drug class for a thesis background section.
- A researcher wants a documented PubMed search strategy and screening log for a topic.
- A team needs a comparison of evidence quality across studies on one intervention.

## When NOT to use
- General non-medical literature surveys: use `literature-review`.
- Summarizing one patient's chart or report: use `clinical-document-summary`.

## Procedure
1. Convert the question to PICO (population, intervention, comparator, outcome) and state study designs eligible; define inclusion and exclusion criteria before searching.
2. Build the search: MeSH terms plus free-text synonyms joined with AND/OR, per database (for example PubMed, Cochrane Library, Embase if access exists); record exact strings, date and result counts.
3. Deduplicate, then screen titles/abstracts and full texts; log counts and exclusion reasons for a PRISMA flow diagram.
4. Extract per study: design, sample size, population, intervention, comparator, outcome measure, effect size with confidence interval, funding.
5. Appraise risk of bias with a design-appropriate tool (for example RoB 2 for randomized trials, ROBINS-I for non-randomized, AMSTAR 2 for reviews); confirm which tool fits.
6. Rate certainty per outcome with GRADE factors (risk of bias, inconsistency, indirectness, imprecision, publication bias).
7. Write the synthesis, stating where evidence is absent or conflicting.

## Output
Review document with PICO, search log, flow counts, evidence table, risk-of-bias table, graded conclusions, and limitations.

## Verify
- Every cited study exists and the identifier (PMID or DOI) resolves to the stated paper.
- Reported numbers match the source tables, including CI direction.
- Search strings are reproducible and counts add up through the flow.

## Limits
This is educational research support, not medical advice or a clinical guideline. Conclusions affecting care must be reviewed by a qualified clinician or methodologist.
