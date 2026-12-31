---
name: tdd
description: Test-driven development, fused edition — Pocock's red-green vertical-slice loop with Karpathy's simplicity and surgical-change rules embedded in every cycle. Use when building features or fixing bugs test-first, when the user mentions tests, red-green, or TDD, or whenever engineering-core Phase 2 (Build) begins.
license: MIT
---

# TDD (Fused)

The red → green loop (Pocock), where every green must also be the **simplest possible green** (Karpathy).

## Seams — agree before writing anything

A **seam** is the public interface you test at. Tests live at seams, never against internals.

- Before the first test, list the seams under test and confirm them with the user.
- Prefer existing seams. The fewer seams, the better — the ideal number is one.
- Ask: "What's the public interface, and which seams should we test?"

## The loop — one vertical slice per cycle

1. **Red.** Write ONE failing test at an agreed seam. Expected values must come from an independent source of truth (a worked example, the spec) — never recomputed the way the code computes them.
2. **Green — simplest possible.** Write the minimum code that passes. *(Karpathy)*: no features beyond this test, no abstractions for single-use code, no error handling for impossible scenarios, no speculative flexibility. Write the specific function; generalize only when a second caller appears.
3. **Check the diff.** *(Karpathy)*: every changed line traces to this slice. Don't "improve" adjacent code. Match existing style even if you'd do it differently.
4. **Repeat** with the next slice, informed by what the last cycle taught you (tracer bullet).

**Refactoring is not part of the loop** — it belongs to review, after the slices are done.

## Anti-patterns (from both sources)

- **Horizontal slicing** (Pocock) — all tests first, then all code. Bulk tests verify *imagined* behavior. Always vertical: one test → one implementation.
- **Implementation-coupled tests** (Pocock) — mocking internal collaborators, testing private methods, verifying through side channels. Tell: the test breaks on refactor though behavior didn't change.
- **Tautological tests** (Pocock) — assertion recomputes the expected value the way the code does; passes by construction.
- **Over-engineering under test cover** (Karpathy) — using "the tests pass" to justify 200 lines that could be 50. Passing tests don't excuse complexity. Senior engineer test applies to every green.
- **Silent interpretation** (Karpathy) — writing a test for the "most likely" reading of an ambiguous requirement. Surface the ambiguity first.

## A good test

Reads like a specification ("user can checkout with valid cart"), exercises behavior through the public interface, and survives refactors. If naming the test is hard, the seam is probably wrong.

## Done when

- All agreed seams have their slices, each green with the simplest passing code.
- Full suite run once at the end (not after every slice — keep the loop fast).
- Diff passes the trace test.
