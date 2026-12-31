---
name: lab-result-explanation
group: healthcare-life-sciences
description: "Explains lab test results in plain language: units, reference intervals, flags, derived values and typical non-diagnostic reasons for a change. Pick it when someone needs a result decoded for education."
keywords_th: ["อ่านผลแลป", "แปลผลเลือด", "ค่าปกติ", "ผลตรวจเลือดผิดปกติ", "อธิบายผลตรวจ", "ค่า eGFR", "ค่าน้ำตาลสะสม"]
keywords_en: ["lab report interpretation", "reference range", "blood test explained", "CBC", "eGFR", "lipid panel", "abnormal flag"]
related: ["medical-terminology", "patient-education", "clinical-guideline-retrieval", "medication-information"]
---
# lab-result-explanation

## When to use
- A user pastes a CBC, lipid panel or HbA1c and wants each line explained in plain language.
- A user asks why a result carries an H or L flag and whether units (mg/dL vs mmol/L) change the reading.
- A caregiver wants a trend across several dates summarized for a doctor visit.

## When NOT to use
- Choosing or adjusting a drug dose: use `medication-information`.
- Looking up guideline cut-offs or treatment thresholds: use `clinical-guideline-retrieval`.

## Procedure
1. Strip identifiers (name, HN, national ID, DOB) before analysis; keep only age band, sex and specimen date.
2. Record per analyte: value, unit, the reporting lab's own reference interval and flag. Never substitute a textbook range for the lab's.
3. Normalize units only with a stated factor (for example glucose mg/dL x 0.0555 = mmol/L) and show the factor.
4. Recompute derived values when inputs are present: anion gap = Na - (Cl + HCO3); corrected calcium = Ca + 0.8 x (4.0 - albumin g/dL); confirm which eGFR equation the lab used.
5. For trends, compare values only from the same lab and method; flag changes smaller than the assay's known variability as uncertain.
6. Explain each flagged item as general meaning plus common non-disease causes (fasting state, hydration, hemolysis, recent exercise) without naming a diagnosis.
7. List questions to bring to the treating clinician.

## Output
A table (analyte, value, unit, lab range, flag, plain-language meaning), a short trend note, and a question list for the clinician, in Thai prose with English test names.

## Verify
- Every value and unit matches the source exactly, with no swapped decimals.
- Ranges quoted are the lab's own, not generic.
- No sentence states or implies a diagnosis or treatment change.

## Limits
This output is educational and not medical advice. Interpretation and any action must come from the treating physician, who knows the clinical context. Urgent symptoms require immediate care, not this explanation.
