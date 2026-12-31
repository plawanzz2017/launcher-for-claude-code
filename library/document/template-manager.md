---
name: template-manager
group: document-office-automation
description: "Creates and maintains reusable document templates with style-based formatting, placeholder schema, versioning and a test render. Use to standardize recurring documents."
keywords_th: ["จัดการเทมเพลต", "เทมเพลตเอกสาร", "แม่แบบเอกสาร", "ตัวแปรในเอกสาร", "มาตรฐานรูปแบบเอกสาร", "ควบคุมเวอร์ชันแม่แบบ"]
keywords_en: ["document template", "placeholder schema", "mail merge", "style guide", "template versioning", "boilerplate"]
related: ["document-formatting", "document-creator", "form-generator", "document-editor"]
---
# template-manager

## When to use
- Staff copy old files and edit them by hand, producing inconsistent letters or reports.
- A template library has duplicates and no version or owner, and must be consolidated.
- A template must be filled automatically from data such as a spreadsheet row.

## When NOT to use
- One-off restyling of a single finished file: use `document-formatting`.
- Authoring original content from scratch: use `document-creator`.

## Procedure
1. Inventory existing templates: path, purpose, owner, last modified, and which are duplicates or obsolete. Do not remove or overwrite any file; list candidates for the user to decide.
2. Define formatting through named styles (headings, body, table, caption), not manual bold or spacing, so one change updates every document.
3. Define a placeholder schema in a table: name such as {{client_name}}, type, source field, format, required flag, fallback.
4. Set the naming convention and semantic version (major.minor), document ID and a change log inside the template.
5. Lock fixed regions such as legal text and logos; leave only placeholder regions editable.
6. Test-render with three data sets: typical, empty optional fields, and extreme length including Thai text without spaces.
7. Publish with short usage instructions and a deprecation note on superseded versions.

## Output
The template file or set, a placeholder schema table, a version log and a test-render report with defects found.

## Verify
- No unreplaced {{placeholder}} text survives in any test render.
- Styles propagate correctly: changing one style alters all matching elements.
- Each template has exactly one current version, owner and ID.
