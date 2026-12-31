---
name: form-generator
group: document-office-automation
description: "Designs fillable forms (Word or PDF) with typed fields, validation rules, signature blocks and tab order. Use for application, request or approval forms."
keywords_th: ["สร้างแบบฟอร์ม", "ฟอร์มกรอกข้อมูล", "แบบฟอร์มขออนุมัติ", "แบบฟอร์ม PDF กรอกได้", "ใบสมัคร", "ช่องลงนาม"]
keywords_en: ["fillable PDF", "AcroForm", "request form", "application form", "content controls", "field validation"]
related: ["wireframe-generator", "template-manager", "approval-workflow", "document-creator"]
---
# form-generator

## When to use
- A paper request or leave form must become a fillable digital form.
- A new application form needs required fields, formats and approval signatures.
- Existing form data keeps arriving malformed and needs stricter field rules.

## When NOT to use
- Designing an interactive web or app screen: use `wireframe-generator`.
- Defining multi-step approvals and routing logic: use `approval-workflow`.

## Procedure
1. Inventory the fields from the user's source form or process: label, data type, required or optional, example value, who fills it.
2. Choose the medium: PDF AcroForm for external distribution, Word content controls for internal editing. Confirm with the user.
3. Group fields into sections in logical reading order and set tab order to match.
4. Define validation per field: date format, numeric ranges, dropdown lists for closed sets, and the Thai national ID check (13 digits; sum of digits 1 to 12 times weights 13 down to 2, take mod 11, check digit = (11 minus remainder) mod 10).
5. Add instructions, units and a privacy notice where personal data is collected; collect only fields the process needs.
6. Add signature, date and approver blocks matching the approval chain.
7. Give fields stable machine names (for example applicant_name) so exported data maps cleanly to a spreadsheet or database.
8. Test with sample, empty and maximum-length Thai and English entries.

## Output
A fillable form file, a field dictionary table (name, type, rule, required) and notes on validation limits.

## Verify
- Tab order follows visual order and every required field is flagged.
- Long text and Thai characters do not clip or overflow.
- Exported field names match the field dictionary exactly.
