---
name: technical-documentation
group: document-office-automation
description: "Writes technical docs such as user guides, how-tos, API references and runbooks, with commands tested and versions stated. Use when readers must follow exact steps."
keywords_th: ["เอกสารเทคนิค", "คู่มือการใช้งาน", "คู่มือติดตั้ง", "เขียน README", "runbook", "เอกสารอธิบายระบบ"]
keywords_en: ["user guide", "how-to guide", "API reference", "runbook", "installation guide", "Diataxis"]
related: ["software-documentation", "knowledge-base-builder", "diagram-generator", "training-material"]
---
# technical-documentation

## When to use
- A system lacks an installation and configuration guide that a new engineer can follow.
- An operations team needs a runbook with exact commands, expected output and rollback steps.
- Existing notes must be reorganized into a reference plus how-to set.

## When NOT to use
- Inline code comments or docstrings for a codebase: use `software-documentation`.
- Slide-based training content: use `training-material`.

## Procedure
1. Identify the audience and their prior knowledge, and classify each page as tutorial, how-to, reference or explanation (Diataxis). Do not mix types on one page.
2. Record the exact product versions, OS and prerequisites the doc applies to.
3. Outline: overview, prerequisites, steps, configuration reference, troubleshooting, glossary, change log.
4. Write steps as one action per numbered line, with the expected result after each; tag code blocks with their language.
5. Run or dry-run every command in a clean environment where possible; where not possible, mark the step unverified.
6. Use placeholders such as <API_KEY> in examples; never include real credentials.
7. Add diagrams only when they carry information the text cannot, and caption each.
8. Check heading hierarchy, table of contents, internal links, and that every term is defined at first use.

## Output
A formatted document with version stamp and change log, plus a list of unverified steps and open questions for the owner.

## Verify
- A reader following only the steps reaches the stated end state.
- Commands, file paths and version numbers match the source system.
- No step depends on an undefined prerequisite or term.
