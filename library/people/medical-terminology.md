---
name: medical-terminology
group: healthcare-life-sciences
description: "Decodes and translates medical terms, abbreviations and codes (ICD, SNOMED CT, LOINC, MeSH) between English and Thai, flagging ambiguous abbreviations. Pick it for terminology questions and glossaries."
keywords_th: ["ศัพท์แพทย์", "คำย่อทางการแพทย์", "แปลศัพท์การแพทย์", "รหัส ICD", "ความหมายคำศัพท์", "อภิธานศัพท์แพทย์", "ราก คำนำหน้า คำต่อท้าย"]
keywords_en: ["medical abbreviations", "ICD-10", "SNOMED CT", "MeSH", "LOINC", "word roots prefix suffix", "glossary", "do-not-use list"]
related: ["medical-coding-support", "patient-education", "lab-result-explanation", "document-translator"]
---
# medical-terminology

## When to use
- A user meets an unfamiliar term or abbreviation in a report and needs its meaning in context.
- A team needs a bilingual English-Thai glossary for a clinical document or app screen.
- A developer needs to map free-text terms to a standard vocabulary for a health data field.

## When NOT to use
- Assigning billing or diagnosis codes for a claim: use `medical-coding-support`.
- Translating a whole document: use `document-translator`.

## Procedure
1. Capture the term exactly as written with its surrounding sentence, specialty and document type, since meaning depends on context.
2. Break the term into prefix, root and suffix (for example, nephr- kidney, -itis inflammation) and give the literal meaning before the clinical one.
3. For abbreviations, list all plausible expansions and pick by context. Mark known hazards such as U, IU, QD, trailing zeros and MS (morphine vs magnesium sulfate vs multiple sclerosis) as ambiguous and recommend spelling out.
4. Where a code is requested, name the vocabulary and release (ICD-10, ICD-10-TM, ICD-11, SNOMED CT, LOINC, MeSH) and confirm which edition the user's system uses before giving a code.
5. Provide the Thai rendering from an established source such as a Thai medical council or society glossary; if none is found, say so and mark the Thai as a suggested translation.
6. Distinguish synonyms, eponyms and brand names from the preferred term.
7. Record the source for every definition.

## Output
A glossary table: term, expansion, literal breakdown, plain meaning, Thai equivalent, code with vocabulary and version if requested, source.

## Verify
- Each ambiguous abbreviation lists more than one expansion and states the chosen one with its reason.
- Codes exist in the stated edition.
- Thai terms match a cited glossary or are labeled as suggestions.

## Limits
Definitions are educational and not medical advice. Clinical meaning in a specific record must be confirmed by the treating clinician or a certified coder.
