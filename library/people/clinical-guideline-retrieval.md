---
name: clinical-guideline-retrieval
group: healthcare-life-sciences
description: "Finds and appraises clinical practice guidelines for a defined question, extracting recommendations with strength, evidence grade, date and issuer. Pick it when you need guideline-backed statements with citations."
keywords_th: ["แนวทางเวชปฏิบัติ", "ค้นไกด์ไลน์", "CPG", "ระดับหลักฐาน", "คำแนะนำการรักษา", "แนวทางสมาคมแพทย์", "เปรียบเทียบไกด์ไลน์"]
keywords_en: ["clinical practice guideline", "recommendation strength", "GRADE", "AGREE II", "PICO question", "NICE guideline", "evidence level", "guideline update"]
related: ["medical-literature-review", "evidence-grading", "medication-information", "source-verification"]
---
# clinical-guideline-retrieval

## When to use
- A clinician or student asks what current guidelines recommend for a named condition and population.
- Two societies appear to disagree and the differences need a side-by-side comparison.
- A hospital committee needs the guideline basis for a protocol, with versions and dates.

## When NOT to use
- Grading the quality of individual studies or a body of trials: use `evidence-grading`.
- Running a broad literature search across primary papers: use `medical-literature-review`.

## Procedure
1. Frame the question as PICO (population, intervention, comparator, outcome) and fix country or setting, since resource and approval differ.
2. Search issuer sites and registries first (national societies, WHO, NICE, the relevant Thai professional society); list sources searched and the date.
3. Screen candidates: current version, named issuing body, declared conflicts of interest, and whether a systematic review underpins it. Optionally score with AGREE II domains and say that you did.
4. Extract each recommendation verbatim with its strength label and evidence grade as the guideline defines them; do not convert one scale into another without saying so.
5. Note publication date, last review date and any later amendments or retractions.
6. Build a comparison matrix across guidelines and flag where population, thresholds or definitions differ.
7. State what is missing: no guideline found, outdated, or based on expert opinion only.

## Output
A cited summary with a matrix (guideline, issuer, year, recommendation, strength, evidence grade, applicability) and a gap list.

## Verify
- Every quoted recommendation matches the source text and page or section.
- Versions are the latest available, with dates stated.
- Strength and grade labels are kept in the originating scale.

## Limits
This summarizes guidelines for education and is not medical advice. Applying a recommendation to an individual patient requires a qualified clinician's judgment.
