---
name: patient-education
group: healthcare-life-sciences
description: "Turns clinician-approved health content into plain-language handouts for patients using health-literacy methods, teach-back questions and red-flag warnings. Pick it for patient-facing explanations."
keywords_th: ["เอกสารให้ความรู้ผู้ป่วย", "อธิบายโรคให้ผู้ป่วย", "ภาษาง่าย", "คำแนะนำก่อนกลับบ้าน", "แผ่นพับสุขภาพ", "การดูแลตัวเองที่บ้าน", "อาการต้องรีบพบแพทย์"]
keywords_en: ["patient handout", "health literacy", "plain language", "teach-back", "discharge instructions", "red flag symptoms", "reading level", "CDC Clear Communication Index"]
related: ["medical-terminology", "medication-information", "lab-result-explanation", "infographic-creator"]
---
# patient-education

## When to use
- A nurse needs a one-page discharge instruction for a common condition, in plain Thai with English terms where useful.
- A clinic wants a handout on using a device or following a diet, written for low health literacy.
- A user needs an existing technical leaflet rewritten at a simpler reading level.

## When NOT to use
- Decoding a specific person's lab values: use `lab-result-explanation`.
- Retrieving guideline recommendations to base the content on: use `clinical-guideline-retrieval`.

## Procedure
1. Confirm the source content and who approved it (clinician or institution); if none, request it and do not invent clinical advice.
2. Define the audience: age group, language, caregiver or patient, assumed education level, and any vision or hearing needs.
3. Put the single most important action first; keep to 3-5 key messages, short sentences and active voice.
4. Replace jargon with everyday words, giving the medical term once in brackets; check terms against the glossary used by the clinic.
5. Add a red-flag box: symptoms that mean call or go to emergency care now, with the local emergency number to be confirmed by the institution.
6. Write 2-3 teach-back questions (for example, Can you tell me in your own words when you will take this?).
7. Check readability with a named method (such as Flesch-Kincaid for English text, or a Thai reviewer for Thai) and the CDC Clear Communication Index if used.

## Output
A handout draft with key messages, steps, red-flag box and teach-back questions, plus a reviewer sign-off line left blank.

## Verify
- Every clinical statement maps to the approved source.
- Numbers, doses and timings are identical to the source.
- A layperson test reader can state the main action without help.

## Limits
This is educational material and not medical advice. A licensed clinician must review and approve the content before it reaches patients.
