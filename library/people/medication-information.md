---
name: medication-information
group: healthcare-life-sciences
description: "Summarizes drug information from authorized labels and references: indications, dosing sources, interactions, renal adjustment, warnings. Pick it for medication fact lookup, not prescribing."
keywords_th: ["ข้อมูลยา", "ผลข้างเคียงของยา", "ยาตีกัน", "ขนาดยา", "ยาแพ้", "เอกสารกำกับยา", "ปรับยาตามไต"]
keywords_en: ["drug interaction", "package insert", "adverse effects", "renal dose adjustment", "contraindications", "RxNorm", "ATC code", "Beers criteria"]
related: ["clinical-guideline-retrieval", "patient-education", "medical-terminology", "lab-result-explanation"]
---
# medication-information

## When to use
- A user asks what a drug is for, common adverse effects and what to avoid taking with it.
- A pharmacist or student needs a comparison of two drugs from labeling and a named reference.
- A user wants a medication list checked for duplicate therapeutic classes or known interaction pairs, for discussion with a pharmacist.

## When NOT to use
- Interpreting a blood test value: use `lab-result-explanation`.
- Explaining a condition or care plan to a patient in simple words: use `patient-education`.

## Procedure
1. Identify each drug by generic name (INN), strength and form; map brand names to the ingredient and record the RxNorm or ATC code where known.
2. Use primary sources only: the approved label (Thai FDA or the originating regulator), then a named compendium; record source and revision date. Confirm which compendium the user's institution accepts.
3. Extract indication, route, labeled dose range, contraindications, boxed warnings and pregnancy/lactation statements, quoting the label wording.
4. Check renal and hepatic adjustment notes; if creatinine clearance is relevant, show the Cockcroft-Gault inputs (age, weight, sex, serum creatinine) but do not choose a dose.
5. Screen the list pairwise for interactions; for each, record mechanism (CYP inhibition, additive QT, serotonergic) and the source's severity grade.
6. For older adults, note any entry on the AGS Beers Criteria (confirm current edition).
7. Mark every gap or source disagreement explicitly.

## Output
A per-drug fact sheet plus an interaction table (pair, mechanism, severity, source, date) and a list of items to confirm with a pharmacist or prescriber.

## Verify
- Each dose or warning traces to a cited label or compendium entry.
- Brand-to-generic mapping is correct, including combination products.
- No statement tells the user to start, stop or change a dose.

## Limits
This is educational information and not medical advice. Prescribing, dosing and substitution decisions belong to a licensed physician or pharmacist, who must see the full history, allergies and current labs.
