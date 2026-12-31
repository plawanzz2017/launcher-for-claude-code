---
name: design-patterns
group: programming-software-engineering
description: "Select and apply GoF and related design patterns to remove specific coupling or variation problems, with tests and cost checks. Use when code shows a recurring structural smell."
keywords_th: ["เลือก design pattern", "ใช้ pattern ไหนดี", "แก้โค้ด switch ยาว", "ลด coupling", "Strategy Factory Observer", "ออกแบบเชิงวัตถุ"]
keywords_en: ["Strategy pattern", "Factory", "Observer", "Decorator", "Adapter", "SOLID", "GoF patterns"]
related: ["software-architecture", "code-refactoring", "system-design", "technical-debt-analysis"]
defers_to: ["engineering-core"]
---
# design-patterns

## When to use
- A growing switch or if-else chain on type or mode keeps changing whenever a variant is added.
- Object creation is scattered and tied to concrete classes, blocking testing or substitution.
- A third-party interface does not match the one your code expects.

## When NOT to use
- Choosing system-level structure such as services, layers or data flow: use `software-architecture`.
- Cleaning code with no structural force to resolve: use `code-refactoring`.

## Procedure
1. State the problem as a force: what varies, what must stay stable, and what is coupled today. Point to the exact files and lines.
2. Map the smell to candidates: type switch to Strategy or State; many constructor parameters to Builder; scattered creation to Factory Method or Abstract Factory; incompatible interface to Adapter; added behavior without subclassing to Decorator; one-to-many notification to Observer; complex subsystem to Facade.
3. Check whether the language already solves it more simply (first-class functions, enums with behavior, dependency injection) and apply the rule of three before abstracting.
4. Write or confirm tests around current behavior first so the change is a pure refactoring.
5. Introduce the pattern in the smallest scope, with the pattern name in the class or module name and a short comment explaining the variation point.
6. Count the cost: new types, indirection depth, and whether a new variant now needs a change in one place only.
7. Note alternatives rejected and why, in the PR description or an ADR.

## Output
- Code change applying the pattern, with before/after structure sketch.
- Tests proving behavior is unchanged plus one test adding a new variant.
- Short rationale including rejected options.

## Verify
- All pre-existing tests pass unchanged after the refactoring.
- Adding a new variant touches one new class and no existing conditional.
- A reviewer can name the problem the pattern solves without reading the pattern's definition.
