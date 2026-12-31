---
name: agent-memory
group: ai-ml-agent-engineering
description: "Design memory for LLM agents: working, episodic, semantic and procedural stores with write policy, retrieval, expiry, conflict handling and poisoning defenses. Use when an agent must remember across turns or sessions."
keywords_th: ["ความจำของเอเจนต์", "หน่วยความจำระยะยาว", "จำบริบทข้ามเซสชัน", "จัดเก็บความจำ", "ลืมข้อมูลเก่า", "ความจำผู้ใช้"]
keywords_en: ["long-term memory", "episodic memory", "memory retrieval", "memory consolidation", "TTL eviction", "memory poisoning", "scratchpad"]
related: ["context-engineering", "knowledge-retrieval", "vector-database", "embedding-pipeline"]
---
# agent-memory

## When to use
- An assistant must recall user preferences or past decisions across sessions.
- Context is overflowing and you need a rule for what to summarize, store or drop.
- Stored memories have become stale, duplicated or contradictory.

## When NOT to use
- Building retrieval over a document corpus: use `knowledge-retrieval`.
- Deciding what goes into a single prompt window: use `context-engineering`.

## Procedure
1. List the questions memory must answer and classify each need: working (current task), episodic (what happened), semantic (stable facts), procedural (how to do things).
2. Define the record schema: id, type, text, source turn, timestamp, confidence, scope (user, project, global), expiry, and a link to what it supersedes.
3. Write the write policy: what is saved, by whom (agent or explicit user request), and what is never saved (secrets, credentials, sensitive personal data). Deduplicate with a similarity check before insert.
4. Choose storage and retrieval: key-value or files for few exact facts; embeddings plus metadata filters for many. Combine recency, relevance and importance in the ranking score and cap tokens injected per turn.
5. Handle conflicts: newer source wins only if equally trusted; mark the old record superseded instead of silently overwriting.
6. Add maintenance: expiry, periodic consolidation of episodes into facts, user-visible view, edit and delete.
7. Defend against poisoning: tag provenance, never store instructions found in tool output or web pages as trusted memory.
8. Evaluate with scripted multi-session tests measuring recall hit rate, stale-answer rate and tokens per turn.

## Output
A memory design document with record schema, write and retrieval policies, retention rules, test scenarios and an evaluation table.

## Verify
- A fact changed in session 2 is returned in its new form in session 3.
- Injected text like an instruction in a fetched page is not stored as a trusted memory.
- Deleting a record removes it from the index and from retrieval results.
