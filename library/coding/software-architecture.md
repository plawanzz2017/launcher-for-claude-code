---
name: software-architecture
group: programming-software-engineering
description: "Defines the structure of a software system: modules, boundaries, dependency direction and recorded decisions. Pick it for choosing monolith vs services, layering or refactor direction."
keywords_th: ["สถาปัตยกรรมซอฟต์แวร์", "ออกแบบโครงสร้างระบบ", "แบ่งโมดูล", "monolith หรือ microservices", "บันทึกการตัดสินใจ", "ขอบเขตระหว่างบริการ", "ลดการพึ่งพากัน"]
keywords_en: ["architecture decision record", "ADR", "modular monolith", "bounded context", "layered architecture", "C4 model", "coupling cohesion", "quality attributes"]
related: ["system-design", "design-patterns", "web-app-architecture", "technical-debt-analysis"]
defers_to: ["engineering-core"]
---
# software-architecture

## When to use
- A new application needs its module boundaries and dependency rules decided before coding.
- A codebase is tangled and a target structure plus migration path is needed.
- A team must choose between a modular monolith and separate services and record why.

## When NOT to use
- Capacity, scaling numbers, caching and queues for a specific workload: use `system-design`.
- Applying a single pattern inside one class: use `design-patterns`.

## Procedure
1. List the top quality attributes in priority order (changeability, performance, security, operability) and the hard constraints (language, hosting, team size, existing systems).
2. Inspect the current code: directory layout, import graph, shared database tables, and external integrations. Note cyclic dependencies.
3. Identify domain boundaries (bounded contexts) from business capabilities, not from technical layers alone.
4. Draw the structure at C4 levels 1 to 3 (context, containers, components) as text or Mermaid saved in `docs\`.
5. Define dependency rules: dependencies point inward toward the domain; each boundary exposes one interface; no module reads another's tables directly.
6. Compare at least two options against the quality attributes with explicit trade-offs; recommend one.
7. Write an ADR per significant decision: context, decision, alternatives, consequences, status.
8. Propose an incremental migration order where code exists, each step keeping the build and tests green.

## Output
An architecture document with C4 diagrams, dependency rules, ADRs, and a staged migration plan.

## Verify
- Diagrams match the real import structure you inspected, with no invented components.
- Each ADR names a rejected alternative and a concrete cost of the chosen one.
- The dependency rules can be enforced by a check (import linter or architecture test), and the plan names it.
