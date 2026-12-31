---
name: clinical-safety-review
group: healthcare-life-sciences
description: "Review health content or AI output for clinical risk: unsupported claims, dosing errors, missing warnings, out-of-scope advice. Use before patient-facing or clinician-facing material is released."
keywords_th: ["ตรวจความปลอดภัยทางคลินิก", "ความเสี่ยงทางการแพทย์", "ตรวจเนื้อหาสุขภาพ", "ขนาดยา", "ข้อห้ามใช้", "คำเตือนทางการแพทย์", "ข้อมูลสุขภาพผิด"]
keywords_en: ["clinical risk review", "unsupported medical claim", "dosing error check", "contraindication", "patient safety", "health misinformation", "scope of advice"]
related: ["medication-information", "evidence-grading", "hallucination-checking", "clinical-guideline-retrieval"]
---
# clinical-safety-review

## When to use
- A patient education leaflet or chatbot answer needs a safety check before publication.
- An AI-generated clinical summary must be checked for fabricated or altered facts.
- A draft states drug doses, thresholds or treatment advice that a clinician must verify.

## When NOT to use
- Looking up a drug's labelled information: use `medication-information`.
- Rating strength of study evidence: use `evidence-grading`.

## Procedure
1. Define scope: audience (patient or clinician), intended use, and the reference guideline or label the content is supposed to follow; name which version must be confirmed.
2. Split the content into atomic claims (diagnosis, dose, unit, frequency, route, threshold, duration).
3. For each claim, locate the supporting source; mark supported, contradicted, or unverifiable.
4. Check high-harm patterns: unit confusion (mg vs mcg, mg/kg), decimal errors, paediatric or renal adjustment omitted, missing contraindication or interaction, advice that delays urgent care.
5. Check scope: the text must not diagnose an individual or replace a clinician; emergency red-flag wording must be present where relevant.
6. Check privacy: no identifiable patient data in the content or examples.
7. Rate each finding by severity (could cause harm, misleading, cosmetic) and propose a neutral correction.

## Output
A findings table: claim, source status, severity, suggested fix, and a short list of items requiring clinician sign-off, plus an explicit statement of what was not checked.

## Verify
- Every dose and unit was compared with the cited source, not recalled.
- No claim is marked supported without a named reference.
- High-severity findings are listed first and none were silently edited.

## Limits
Not medical advice and not a substitute for a licensed clinician or pharmacist. Release decisions, diagnosis, dosing and treatment choices must be made by qualified professionals.
