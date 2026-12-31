---
name: diagnose
description: Bug diagnosis discipline, fused edition — Pocock's build-a-feedback-loop-first method with Karpathy's first-principles, verify-the-data, and honest-about-confusion rules. Use when anything is broken, throwing, failing, flaky, or slow, when the user says debug/diagnose/fix, or whenever engineering-core Phase 3 (Debug) begins. Use even for "quick" bugs — guessing is the failure this skill prevents.
license: MIT
---

# Diagnose (Fused)

**Rule zero (Pocock):** No hypothesis before a feedback loop exists.
**Rule zero-point-five (Karpathy):** No blaming the logic before you've looked at the actual data.

## Phase 1 — Build a tight feedback loop

This is the skill; everything else is mechanical. You need **one command** that goes red on *this exact bug* and green when it's fixed.

Ways to construct one, in rough order of preference:

1. Failing test at whatever seam reaches the bug
2. curl / HTTP script against a dev server
3. CLI invocation with a fixture input, diffed against known-good output
4. Headless browser script asserting on DOM/console/network
5. Replay a captured trace (real payload saved to disk, replayed in isolation)
6. Throwaway harness — minimal subset of the system exercising the bug path
7. Property/fuzz loop for "sometimes wrong" bugs — 1000 random inputs
8. Bisection harness (`git bisect run`) if the bug appeared between two known states
9. Differential loop — same input through old vs new version, diff outputs

Then **tighten**: faster (seconds not minutes), sharper (assert the exact symptom, not "didn't crash"), deterministic (pin time, seed RNG). Non-deterministic bugs: raise the reproduction rate until debuggable — loop 100×, add stress, narrow timing.

*(Karpathy)*: if you genuinely cannot build a loop, **stop and say so** — "I can't reproduce this yet" beats a confident guess. List what you tried; ask for a captured artifact (log dump, HAR, recording) or environment access. Do not hypothesise without a loop.

**Gate:** paste the command and its red output before proceeding.

## Phase 2 — Look at the actual data *(Karpathy)*

Before theorising about the code:

- Print the real inputs at the failure point. Look at the actual bytes/rows/payloads, not what they're "supposed" to be.
- Check shapes, types, encodings, nulls, whitespace, timezones — the boring things that cause most bugs.
- State what you observe as fact, separately from what you infer.

## Phase 3 — Minimise (first-principles reduction)

Shrink the repro to the smallest scenario that still goes red. Cut inputs, callers, config, and steps one at a time, re-running the loop after each cut.

Done when **every remaining element is load-bearing** — removing any one makes it go green. A minimal repro shrinks the hypothesis space and becomes the regression test.

## Phase 4 — Hypothesise and fix, one variable at a time

- State the hypothesis explicitly before testing it. If it's shaky, say "this is sketchy" — don't dress a guess as a diagnosis.
- Change one thing, run the loop, observe. Never stack multiple changes.
- The fix must make the Phase 1 command go green **and** be surgical: every changed line traces to the root cause. Revert exploratory edits.

## Phase 5 — Lock it in

- The minimal repro becomes a permanent regression test at the seam.
- Add the guard that stops the cause from coming back; a restart or manual repair alone is not a fix.
- Full suite once, to confirm no collateral damage.
- Note the root cause in the commit message — future sessions shouldn't re-diagnose it.

## Anti-patterns

- Reading code to build a theory before a red-capable command exists
- "Fixed it" without the loop going green (fixing a nearby bug, not the user's bug)
- Shotgun debugging — changing several things at once
- Confident narration of an unverified hypothesis *(the Karpathy sin: false confidence over honest confusion)*
