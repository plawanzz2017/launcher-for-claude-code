---
name: interview-synthesis
group: research-knowledge-management
description: "Synthesize qualitative interview transcripts into coded themes with traceable quotes. Pick it for thematic analysis of interviews, not for numeric survey data."
keywords_th: ["สังเคราะห์บทสัมภาษณ์", "วิเคราะห์ธีมสัมภาษณ์", "ถอดเทป", "การลงรหัสข้อมูลเชิงคุณภาพ", "สรุปผลสัมภาษณ์", "affinity diagram", "ข้อมูลเชิงคุณภาพ"]
keywords_en: ["thematic analysis", "qualitative coding", "codebook", "affinity mapping", "saturation", "transcript analysis", "inter-coder agreement"]
related: ["survey-analysis", "ux-research", "interview-question-builder", "customer-feedback-analysis"]
---
# interview-synthesis

## When to use
- You have several interview transcripts or notes and need cross-participant themes.
- A product or policy team needs pain points backed by quotes with participant IDs.
- You must show whether findings are consistent across participant groups.

## When NOT to use
- Building the question guide before fieldwork: use `interview-question-builder`.
- Quantifying closed-ended questionnaire data: use `survey-analysis`.

## Procedure
1. Record study aim, participant count, recruitment criteria and consent/anonymization status; replace names with IDs (P01, P02) before analysis.
2. Read all transcripts once without coding, then note first impressions as memos.
3. Open-code line by line or by segment; build a codebook with code name, definition, inclusion/exclusion rule and an example quote.
4. Group codes into candidate themes (Braun and Clarke style); check each theme against the coded extracts and then against the full dataset.
5. Build a participant-by-theme matrix to count how many participants support each theme; report counts as n of N and avoid percentages for small samples.
6. Seek disconfirming cases and record them; separate what participants said from your interpretation.
7. If two coders are available, compute Cohen's kappa on a double-coded subset and resolve disagreements; otherwise state single-coder limitation.
8. Judge saturation: note at which interview new codes stopped appearing.

## Output
A codebook table, a theme report (definition, supporting n of N, 2-3 verbatim quotes with participant ID and timestamp or line) and a limitations note.

## Verify
- Every quote traces to a transcript location and is verbatim, not paraphrased.
- Each theme is supported by more than one participant or is explicitly labelled as single-case.
- Disconfirming evidence and sampling limits appear in the report.
