---
name: code-refactoring
group: programming-software-engineering
description: "Restructure existing code without changing behavior: extract, rename, remove duplication, split modules, guarded by tests. Pick it when code is hard to change but works."
keywords_th: ["รีแฟคเตอร์โค้ด", "ปรับโครงสร้างโค้ด", "ลดโค้ดซ้ำ", "แยกฟังก์ชันยาว", "จัดระเบียบโค้ด", "โค้ดอ่านยาก"]
keywords_en: ["refactor", "extract method", "remove duplication", "code smells", "characterization tests", "split large class", "rename safely"]
related: ["unit-testing", "design-patterns", "technical-debt-analysis"]
defers_to: ["engineering-core", "tdd"]
---
# code-refactoring

## When to use
- A function or class has grown to hundreds of lines with mixed responsibilities and every change breaks something.
- Similar logic is copy-pasted in several places and fixes must be applied repeatedly.
- A module needs a cleaner seam (interface, dependency injection) before a new feature can be added.

## When NOT to use
- Behavior must change or a bug must be fixed: use `debugging` first.
- Rewriting a system on a new platform: use `legacy-code-migration`.

## Procedure
1. State the goal and the boundary: which files, which public interfaces must stay stable. Refactoring never mixes with behavior changes in the same commit.
2. Establish a safety net: run the existing tests and record the baseline. Where coverage is missing, add characterization tests that pin current outputs, including odd ones, for the code you will touch.
3. Identify smells with evidence: long method, large class, duplicated blocks, feature envy, primitive obsession, deep nesting, high cyclomatic complexity from the project's linter or metrics tool.
4. Plan small steps, each leaving the build green: rename, extract function, move method, introduce parameter object, replace conditional with polymorphism, invert dependency.
5. Apply one step at a time using IDE-assisted or tool-assisted refactorings where available; run the tests after every step and commit at each green point.
6. Search for all usages (including reflection, string-based lookups, config and docs) before renaming or deleting anything.
7. Compare before and after: public signatures, outputs on the pinned cases, and performance on any hot path.
8. Remove dead code only after confirming zero references, and describe each step in commit messages.

## Output
A series of small commits or a patch with a plan, the added characterization tests, and a note on what was intentionally left unchanged.

## Verify
- The full test suite passes at every step, and the characterization tests were not edited to make them pass.
- No public signature, serialized format or database field changed unless declared.
- Complexity or duplication metrics improved on the targeted code, and a reference search confirms nothing was left pointing at removed names.
