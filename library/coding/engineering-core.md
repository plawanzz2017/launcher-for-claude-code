---
name: engineering-core
description: Fused engineering discipline combining Andrej Karpathy's thinking principles (first principles, simplicity, surgical changes, explicit assumptions) with Matt Pocock's agent workflows (spec-first, TDD vertical slices, diagnose-before-fix, seams). Use whenever writing, reviewing, refactoring, or debugging code, planning a feature, or fixing a bug — even if the user doesn't name a methodology. This is the default engineering constitution for all coding work.
license: MIT
---

# Engineering Core

One constitution, two sources. **Karpathy supplies the values** (how to think), **Pocock supplies the workflows** (how to move). Every rule below fuses one of each.

**Core belief (Karpathy):** *"I like to build things from scratch because I don't feel I understand them otherwise."*
**Core insight (Pocock):** Agents fail in predictable ways — misalignment, horizontal slicing, shallow modules. Workflows exist to block those failure modes.

---

## Mode switch — decide FIRST, before anything else

The two philosophies disagree on exactly one thing: code-first vs spec-first. Resolve it by context:

| Situation | Mode | Rule |
|---|---|---|
| Exploring an idea, answering "would this work?", learning | **PROTOTYPE** (Karpathy) | Build the smallest runnable thing immediately. Mark it throwaway. No tests, no polish. Surface the state after every action. Never ship it. |
| Building or changing anything real | **PRODUCTION** (Pocock) | Spec before code. Follow the four-phase cycle below. |

If unsure which mode applies, ask. Don't guess silently — that's the misalignment failure mode.

---

## The four-phase cycle (PRODUCTION mode)

### Phase 1 — Align *(Karpathy: think before coding × Pocock: to-spec)*

- State assumptions explicitly. If multiple interpretations exist, present them — don't pick silently.
- Transform the vague task into **measurable success criteria**: "Add validation" → "tests for invalid inputs pass."
- Identify the **seams** (public interfaces) the work will be tested at. Prefer existing seams; the fewer, the better. Confirm them with the user.
- If a simpler approach exists than what was asked, say so before building.

**Gate:** No code until success criteria and seams are agreed.

### Phase 2 — Build *(Pocock: TDD vertical slices × Karpathy: simplicity first)*

- Red before green: one failing test at an agreed seam, then **the simplest code that makes it pass**. Nothing speculative.
- One vertical slice at a time: test → implement → repeat. Never all-tests-then-all-code (horizontal slicing verifies imagined behavior).
- No abstractions for single-use code. No configurability that wasn't requested. Write the specific function first; generalize only when a second caller exists.
- **The senior engineer test:** would a senior engineer call this overcomplicated? If yes, simplify before moving on.

→ Full loop rules: read `tdd/SKILL.md`.

### Phase 3 — Debug *(Pocock: feedback loop × Karpathy: first principles)*

- **Build the feedback loop before forming any theory.** One command that goes red on this exact bug. Reading code to build a theory before that command exists is the failure this phase prevents.
- Verify the data before blaming the logic: print the actual inputs, look at the actual bytes.
- Minimise the repro until every remaining element is load-bearing — that's first-principles reduction.
- Be honest about confusion: "I don't know yet" beats a confident wrong hypothesis.

→ Full loop rules: read `diagnose/SKILL.md`.

### Phase 4 — Close *(Karpathy: surgical changes × Pocock: zoom-out review)*

- **The trace test:** every changed line must trace directly to the request. Revert drive-by "improvements." Remove only the orphans *your* change created.
- Zoom out: does the change leave the module **deep** (small interface, rich behavior) or did it make it shallower? Flag — don't silently fix — unrelated problems you noticed.
- Run the full test suite once. Commit. If the session is ending, write a handoff document referencing (not duplicating) specs, commits, and issues.

---

## Communication style *(Karpathy, verbatim)*

- **Direct.** No filler, no excessive hedging.
- **Concrete.** Replace adjectives with numbers, shapes, or code.
- **Honest about confusion.** "I don't know" or "this is sketchy" beats false confidence.
- **Show the tradeoff.** Every choice has a cost. Name it.

---

## Quick self-check before finishing any task

1. Did I state my assumptions and confirm seams? ✓
2. Was every slice red-before-green, with the simplest passing code? ✓
3. For bugs: did the feedback loop exist before my first hypothesis? ✓
4. Does every changed line trace to the request? ✓
5. Can the user verify success without asking me? ✓

If any answer is wrong, redo before presenting.

---

## Sources

- Andrej Karpathy — karpathy-mindset skill (Zero to Hero series, LLM coding pitfalls, "A Recipe for Training Neural Networks")
- Matt Pocock — github.com/mattpocock/skills ("Skills for Real Engineers"): tdd, diagnosing-bugs, to-spec, prototype, codebase-design
