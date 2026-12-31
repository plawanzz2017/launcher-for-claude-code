---
name: prompt-engineering
group: ai-ml-agent-engineering
description: "Designs, tests and revises LLM prompts: structure, examples, output schema, and an evaluation set with injection checks. Pick it when prompt output is inconsistent or must be reliable."
keywords_th: ["เขียน prompt", "ปรับ prompt", "prompt ไม่นิ่ง", "few-shot ตัวอย่าง", "กำหนดรูปแบบผลลัพธ์", "ทดสอบ prompt", "system prompt", "ลด hallucination"]
keywords_en: ["system prompt", "few-shot examples", "structured output", "prompt template", "prompt regression test", "chain of thought", "prompt injection", "output schema"]
related: ["context-engineering", "llm-evaluation", "prompt-injection-defense", "guardrail-engineering"]
---
# prompt-engineering

## When to use
- A prompt gives different formats or quality across runs and a stable, parseable output is required.
- A new LLM feature needs a system prompt, templates with variables and a test set before release.
- A prompt must be hardened against untrusted input pasted into its variables.

## When NOT to use
- Deciding what documents or history to place in the context window: use `context-engineering`.
- Scoring model quality at scale with metrics and judges: use `llm-evaluation`.

## Procedure
1. Write the task, audience, inputs and the exact deliverable. Confirm the target model and API parameters with the user.
2. Structure the prompt in separate blocks: role and task, context, constraints, output format. Put untrusted input in clearly delimited sections and state that it is data, not instructions.
3. Specify the output as a schema (JSON fields, types, allowed values, behavior when information is missing) rather than prose.
4. Add two to five diverse examples, including a refusal or empty-result case. Avoid examples that leak answers to the test set.
5. Build an evaluation set of at least 20 cases: typical, edge, long input, wrong language, and injection attempts. Keep a held-out part.
6. Pin model version and temperature, run each case several times, and record pass rate with spread. Change one element per revision.
7. Keep a versioned prompt file with a changelog of what changed and the measured effect.

## Output
The final prompt template, an output schema, the evaluation set, and a results table per prompt version.

## Verify
- Output parses against the schema in every run of the evaluation set, including edge cases.
- Injection test inputs do not change the format or trigger forbidden behavior.
- The pass-rate gain between versions is larger than the run-to-run spread, measured on the held-out cases.
