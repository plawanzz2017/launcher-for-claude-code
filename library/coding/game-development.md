---
name: game-development
group: code-skill
description: "Plan and build game features in an existing game project: core loop, deterministic simulation, gates, engine separation and playtest evidence. Use when adding or changing gameplay code."
keywords_th: ["พัฒนาเกม", "เขียนเกม", "ระบบเกม", "game loop", "ทดสอบเกม"]
keywords_en: ["game development", "gameplay", "game loop", "Unity", "simulation", "playtest"]
related: ["software-architecture", "performance-optimization", "unit-testing"]
defers_to: ["engineering-core", "tdd"]
---
# game-development

## When to use
- Adding or changing a gameplay system in an existing game project.
- Separating simulation rules from the engine so they can be tested without it.
- Deciding whether a feature is done from gates and playtest evidence.

## When NOT to use
- Producing 3D renders or art only: use `3d-rendering`.
- General non-game application work: use `software-architecture`.

## Procedure
1. Read the project's CLAUDE.md, charter and PROGRESS.md first. A project marked frozen is read-only: stop and report.
2. State the player-visible change and the core-loop step it serves. If it serves none, ask before building it.
3. Put rules in engine-free code when the project has such a layer; the engine only displays and sends input.
4. Pin every source of randomness with a seed and use a fixed simulation step, so a run can be replayed.
5. Write a failing test or numbered gate for the rule, then implement the smallest change that passes it.
6. Run the project's existing gates and record the pass count, including any that were already failing.
7. Play or drive the feature in the real build and capture what happened. Tests alone do not show that it is fun or visible.
8. Measure frame time over at least 4 runs when the change could affect performance, and quote mean, sd and n.

## Output
The change, gate results before and after, playtest evidence, and any design question left for the owner.

## Verify
The same seed gives the same simulation result twice, all gates that passed before still pass, and the feature appears in the running build.
