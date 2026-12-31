---
name: tool-call-validation
group: ai-governance-enterprise-security
description: "Validate arguments and intent of LLM tool/function calls before execution: schema, bounds, path and URL checks, idempotency, dry run. Use when a model can invoke real tools."
keywords_th: ["ตรวจสอบ tool call", "ตรวจ argument ของ function calling", "JSON schema validation", "กันคำสั่งอันตรายจาก AI", "allowlist URL", "ตรวจก่อนรันเครื่องมือ"]
keywords_en: ["function call validation", "argument sanitization", "schema enforcement", "SSRF allowlist", "path traversal check", "idempotency key"]
related: ["function-calling", "guardrail-engineering", "agent-permission-management", "api-testing"]
---
# tool-call-validation

## When to use
- An agent can run shell commands, SQL, file writes, or HTTP requests chosen by the model.
- Reviewing a tool-using assistant that crashed or did something unintended after a malformed model output.
- Adding a validation layer between an LLM and internal APIs.

## When NOT to use
- Designing how the model declares and selects functions: use `function-calling`.
- Deciding what each agent is permitted to do overall: use `agent-permission-management`.

## Procedure
1. Confirm authorization and list every tool with its side effects: read, write, delete, external send.
2. Define a strict JSON Schema per tool: required fields, types, enums, min and max, string patterns, and `additionalProperties: false` so unknown fields are rejected.
3. Add semantic checks beyond the schema: canonicalize file paths and confirm they stay inside an allowed root, resolve symlinks, and reject `..` segments.
4. Use parameterized queries only; restrict SQL tools to specific statements or read-only roles. For URLs, enforce scheme and host allowlists and block private and link-local address ranges to prevent SSRF, checking after DNS resolution.
5. Compare the call with the user's request and the approved plan; flag mismatches such as a delete when the task was a read.
6. Require idempotency keys for writes, and support a dry-run mode that returns the planned effect for approval.
7. Return structured validation errors to the model so it can retry, with a cap on retries, and enforce rate and size limits.
8. Log each call, validation verdict, and execution result with a correlation ID.

## Output
A validator specification per tool (schema, semantic rules, limits, approval tier), test cases of valid and hostile inputs, and logging fields.

## Verify
- Hostile inputs (path traversal, internal-IP URL, extra fields, oversized values) are all rejected before execution.
- A rejected call produces no side effects.
- Every executed call can be traced to a logged validation verdict.
