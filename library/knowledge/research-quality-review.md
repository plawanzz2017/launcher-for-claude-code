---
name: research-quality-review
group: research-knowledge-management
description: "Audit a research document or study for method validity, citation accuracy, reproducibility and unsupported claims, using a checklist. Pick it as a pre-release QA pass on research."
keywords_th: ["ตรวจคุณภาพงานวิจัย", "ทบทวนงานวิจัย", "ตรวจสอบระเบียบวิธีวิจัย", "ตรวจการอ้างอิง", "ประเมินความน่าเชื่อถืองานวิจัย", "peer review", "ตรวจรายงานวิจัยก่อนส่ง"]
keywords_en: ["methodological appraisal", "CASP checklist", "reproducibility check", "citation audit", "peer review", "claim-evidence mapping", "limitations review"]
related: ["evidence-grading", "fact-checking", "source-verification", "document-quality-checker"]
---
# research-quality-review

## When to use
- A research report or white paper is about to be circulated and needs a rigorous QA pass.
- You are asked to referee a colleague's study design, analysis and conclusions.
- A synthesis cites many sources and you must find broken, outdated or misquoted references.

## When NOT to use
- Rating certainty for each outcome with GRADE-style domains: use `evidence-grading`.
- Checking one factual statement: use `fact-checking`.

## Procedure
1. State the research question, claimed contributions and intended audience; extract each conclusion into a claim list with ID.
2. Map each claim to its supporting evidence (table, figure, citation); mark claims with no mapped evidence as unsupported.
3. Appraise the design with a fit-for-type checklist (CASP, STROBE for observational, CONSORT for trials, PRISMA for reviews); note which items are missing.
4. Check sampling and measurement: sample size justification, selection bias, validity of instruments, confounders handled.
5. Check statistics: test choice matches data type, effect sizes and confidence intervals reported, multiple comparisons handled, p-values not over-interpreted.
6. Audit citations: open each reference, confirm it exists, says what is attributed, is the primary source, and has no retraction or correction notice; record the retrieval date.
7. Check reproducibility: data availability, code or protocol, version of tools, and preregistration if applicable.
8. Grade findings as critical, major or minor with a concrete fix for each.

## Output
A review report: claim-evidence table, findings list by severity with locations and recommended fixes, citation audit table and an overall accept/revise verdict.

## Verify
- Every finding points to a specific section, figure or reference.
- Every conclusion in the document appears in the claim list with a status.
- Citations marked valid were actually opened, not judged by title alone.
