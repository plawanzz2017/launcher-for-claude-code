---
name: context-engineering
group: ai-ml-agent-engineering
description: "Design what goes into an LLM or agent context window: budgets, ordering, compaction, isolation and caching. Pick it when agents degrade over long runs or token cost is too high."
keywords_th: ["ออกแบบ context", "context window เต็ม", "ลดค่า token", "บีบอัดบทสนทนา", "หน่วยความจำเอเจนต์", "จัดลำดับ prompt", "prompt caching"]
keywords_en: ["context window budget", "context compaction", "token budget", "prompt caching", "context rot", "long-horizon agent", "tool output truncation"]
related: ["prompt-engineering", "agent-memory", "rag-builder", "source-grounding"]
---
# context-engineering

## When to use
- An agent loses early instructions or repeats itself after dozens of turns because tool output filled the window.
- You are laying out a new agent and must decide what goes in the system prompt, tool schemas, retrieved documents, memory and scratchpad.
- Cost per task is too high and you need a per-section token budget plus cache-friendly ordering.

## When NOT to use
- Wording or tuning one prompt: use `prompt-engineering`.
- Building the retrieval index or chunking corpus: use `rag-builder`.

## Procedure
1. Inventory every context source (system prompt, tool schemas, history, retrieved chunks, tool results, memory) and measure tokens per source with the provider's token counter; confirm which counter the target model offers.
2. Set a budget per section as a share of the window and reserve output headroom (window - max_output - safety margin).
3. Order content with the stable prefix first (system, tools, pinned facts) and volatile content last; confirm the provider's prompt-cache prefix rules and minimum cacheable length.
4. Define compaction: cap each tool result (head/tail plus a pointer to the full artifact), summarize old turns, and trigger at a fixed threshold such as 70% of the window.
5. Mark pinned facts (goal, constraints, decisions) that compaction must never drop.
6. Isolate heavy work in sub-contexts that return only conclusions; wrap untrusted retrieved or tool text in delimiters and keep secrets out of context.
7. Build a long-horizon task set and compare baseline vs engineered context on success rate, tokens and cost per success, with at least 4 runs each (mean and sd).
8. Log tokens per section, compaction events and cache hit rate.

## Output
A context spec: budget table per section, ordering layout, compaction and pinning rules, trust-boundary notes, and an eval table (success, tokens, cost) versus baseline.

## Verify
- Section budgets plus output reserve sum to no more than the window.
- After compaction, a probe question about a pinned fact still gets the right answer.
- Cache hit rate rises when the prefix is unchanged between calls, and success rate does not drop versus baseline across repeated runs.
