---
name: software-documentation
group: programming-software-engineering
description: "Write READMEs, API references, architecture decision records and runbooks that match the code and are tested. Use when a project lacks docs or when existing docs have drifted."
keywords_th: ["เขียน README", "เอกสารโปรเจกต์", "เอกสาร API", "คู่มือติดตั้งรัน", "บันทึกการตัดสินใจสถาปัตยกรรม", "runbook"]
keywords_en: ["README", "architecture decision record", "API reference", "runbook", "docs as code", "Diataxis", "Mermaid diagram"]
related: ["technical-documentation", "diagram-generator", "knowledge-base-builder", "api-design"]
defers_to: ["engineering-core"]
---
# software-documentation

## When to use
- A new developer cannot install, run and test the project from the README alone.
- An API or module has no reference, or the reference no longer matches behavior.
- A design choice needs an architecture decision record before it is forgotten.

## When NOT to use
- Writing end-user manuals or training decks: use `training-material`.
- Documenting an AI system's risks and controls: use `ai-system-documentation`.

## Procedure
1. Name the audience (new developer, operator, API consumer) and sort needs into tutorial, how-to, reference and explanation (Diataxis) so each page has one purpose.
2. Read the code, build files and CI config to collect facts: prerequisites with versions, install, run, test and configuration variables (names and meaning, never real values).
3. Write the README in order: purpose, quickstart, prerequisites, configuration, run, test, project layout, where to get help.
4. Generate API reference from source where possible (OpenAPI, docstrings or type signatures) and add request and response examples with fake data.
5. Record decisions as ADRs: context, options considered, decision, consequences, status, date.
6. Add runbooks for operations: symptom, diagnosis commands, fix, escalation, rollback.
7. Draw architecture as text diagrams (e.g. Mermaid) kept beside the docs in the repo, usually under docs/.
8. Execute every documented command on a clean environment and fix whatever fails.

## Output
- Markdown files (README, docs pages, ADRs, runbooks) in the repo.
- List of facts that could not be confirmed from code, marked as open items.

## Verify
- A person or script following the quickstart on a clean machine reaches a running, tested app.
- Every command, path, endpoint and variable named in the docs exists in the code.
- Internal links resolve and examples contain no credentials or real personal data.
