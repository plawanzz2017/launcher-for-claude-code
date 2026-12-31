---
name: document-classifier
group: document-office-automation
description: "Assigns documents to a defined taxonomy (type, department, sensitivity) with confidence and evidence, routing uncertain ones to review. Use for sorting inbound files."
keywords_th: ["จัดประเภทเอกสาร", "แยกประเภทไฟล์", "จัดหมวดหมู่เอกสาร", "ระดับชั้นความลับ", "คัดแยกเอกสารเข้า", "ติดป้ายเอกสาร"]
keywords_en: ["document triage", "taxonomy labeling", "sensitivity label", "file categorization", "inbound sorting", "multi-label tagging"]
related: ["document-indexing", "records-management", "pii-detection"]
---
# document-classifier

## When to use
- A shared drive or mailbox of mixed files must be sorted into invoice, contract, HR form, report and similar types.
- Documents need sensitivity labels (public, internal, confidential) before sharing or archiving.
- An existing labeling rule set must be tested for accuracy on a sample.

## When NOT to use
- Building a searchable index of contents: use `document-indexing`.
- Setting how long each class is kept: use `document-retention`.

## Procedure
1. Obtain the taxonomy from the user: class names, definitions, one example each, and whether multi-label is allowed. Do not invent classes.
2. Define observable cues per class: title words, form codes, header fields, tax or ID patterns, layout, file type. Use OCR first for scanned files.
3. Classify each file and record the evidence quote or field that drove the label.
4. Score confidence (high, medium, low) from the number of independent cues agreeing; below the agreed threshold, label Needs review rather than guessing.
5. Apply sensitivity labels by rule, and escalate to the higher level when cues conflict.
6. Hand-check a random sample of about 30 to 50 files and build a confusion matrix; report precision and recall per class.
7. Refine cues for the worst confused pairs and re-run only the affected files.

## Output
A CSV with file path, class, sensitivity, confidence and evidence, plus an accuracy summary and the Needs review queue.

## Verify
- Every file has exactly one status: labeled or Needs review.
- Sample precision and recall are reported with sample size.
- Each label is backed by a quoted cue, not by the file name alone.
