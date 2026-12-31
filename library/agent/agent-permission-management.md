---
name: agent-permission-management
group: ai-governance-enterprise-security
description: "Define and enforce what an AI agent may do: per-agent identity, scoped short-lived credentials, tool allowlists, action risk tiers, approvals. Use when giving an agent real tools or data access."
keywords_th: ["สิทธิ์ของ AI agent", "จำกัดสิทธิ์ agent", "allowlist เครื่องมือ", "อนุมัติก่อนทำงานเสี่ยง", "credential ชั่วคราว", "ควบคุมการเข้าถึงของเอเจนต์"]
keywords_en: ["agent permissions", "tool allowlist", "scoped tokens", "least privilege agent", "agent sandbox", "action approval tiers"]
related: ["access-control-design", "tool-call-validation", "human-approval-gate", "guardrail-engineering"]
---
# agent-permission-management

## When to use
- Granting a coding or operations agent access to a database, cloud account, or ticketing system.
- Writing a permission manifest for a multi-agent workflow where each agent has a different role.
- Reviewing an agent that currently runs with the human user's full rights.

## When NOT to use
- Human role models and permission matrices: use `access-control-design`.
- Validating the arguments of individual tool calls: use `tool-call-validation`.

## Procedure
1. Confirm authorization, the agent's task, owner, and environment (dev, staging, production).
2. Give each agent its own identity; never share a human's credentials or a long-lived admin key.
3. List every tool and data source the agent needs, then classify actions into tiers: read-only, reversible write, irreversible or destructive, and external-facing (sending messages, publishing).
4. Build an explicit allowlist per tier. Anything not listed is denied. Require human approval for irreversible and external-facing actions.
5. Issue scoped, short-lived credentials (narrow resource, narrow action, expiry) from a secrets manager; keep them out of prompts and logs.
6. Add limits: rate, spend, rows affected, and a kill switch; run in a sandbox with restricted network egress.
7. Treat content retrieved by the agent as untrusted: it can never widen permissions.
8. Write denial tests (agent tries each out-of-scope tool, resource, and tier) and a revocation drill.

## Output
A permission manifest per agent (identity, tools, tiers, scopes, expiry, limits, approvers), a denial test suite, and an audit trail definition for every granted and denied action.

## Verify
- An out-of-scope tool call is refused by the enforcement layer, not just by the prompt.
- Credentials expire and revocation takes effect within the stated time.
- Destructive actions cannot run without a recorded approval.
