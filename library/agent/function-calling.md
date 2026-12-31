---
name: function-calling
group: ai-ml-agent-engineering
description: "Design and test LLM function/tool calling: JSON Schema tool definitions, argument validation, parallel calls, error returns and call-accuracy evals. Use when a model must invoke tools reliably."
keywords_th: ["เรียกฟังก์ชัน", "function calling", "เครื่องมือของเอเจนต์", "สคีมา JSON", "tool use", "ให้โมเดลเรียก API", "พารามิเตอร์ฟังก์ชัน"]
keywords_en: ["tool use", "JSON schema tools", "tool definition", "parallel tool calls", "structured arguments", "tool_choice", "function schema"]
related: ["tool-call-validation", "tool-router", "mcp-integration", "guardrail-engineering"]
---
# function-calling

## When to use
- Defining a set of tools (e.g. `search_orders`, `create_ticket`) with JSON Schema for an LLM agent.
- The model picks the wrong tool, omits required arguments or hallucinates parameter values.
- Adding parallel tool calls, forced `tool_choice`, or a retry-on-error loop to an existing agent.

## When NOT to use
- Exposing tools through an MCP server: use `mcp-integration`.
- Only validating already-produced calls at runtime: use `tool-call-validation`.

## Procedure
1. List each action the agent needs and split it into one tool per intent; avoid overlapping tools and catch-all `do_anything` tools.
2. Write each schema with typed properties, `enum` for closed sets, `required`, `additionalProperties: false`, and a description stating when to use and when not to use the tool.
3. Mark side-effecting tools (write, send, pay) and decide which need a confirmation step or idempotency key.
4. Define the result contract: structured success payload plus an error shape (code, message, retryable) the model can act on; truncate large outputs.
5. Validate arguments server-side against the schema before execution; never trust model output, and reject on type or range violations.
6. Build an eval set of 30+ prompts covering clear, ambiguous, no-tool-needed and adversarial cases, each with the expected tool and arguments.
7. Measure tool-selection accuracy, argument exact-match, invalid-call rate, and extra-call rate; compare with and without description changes, repeating runs to see variance.
8. Set limits: max tool iterations, timeout per call, token and cost budget per task.

## Output
Tool schema file (JSON), result/error contract, executor with validation, eval dataset and a results table with accuracy per tool and failure categories.

## Verify
- Every schema passes a JSON Schema validator and every required field appears in the eval cases.
- Malformed or injected arguments are rejected before any side effect runs.
- Accuracy is reported over repeated runs, not a single sample, and failures are categorized.
