---
name: mcp-integration
group: ai-ml-agent-engineering
description: "Build or connect Model Context Protocol servers and clients: tools, resources, prompts, transports, auth and permissions. Use when exposing systems to agents via MCP or vetting an MCP server."
keywords_th: ["เชื่อมต่อ MCP", "MCP server", "โปรโตคอลบริบทโมเดล", "ต่อเครื่องมือกับเอเจนต์", "สร้าง MCP", "ปลั๊กอิน MCP", "ตรวจ MCP"]
keywords_en: ["Model Context Protocol", "MCP server", "MCP client", "stdio transport", "streamable HTTP", "tool resources prompts", "mcp.json"]
related: ["function-calling", "tool-router", "agent-permission-management", "api-integration"]
---
# mcp-integration

## When to use
- Wrapping an internal API or database as an MCP server so agents can call it.
- Configuring an agent client to connect to one or more MCP servers.
- Reviewing a third-party MCP server before enabling it.

## When NOT to use
- Plain in-app tool schemas with no MCP server: use `function-calling`.
- Designing generic REST integrations unrelated to agents: use `api-integration`.

## Procedure
1. Decide the primitives: tools (actions), resources (read-only data by URI), prompts (templates); keep reads as resources and side effects as tools.
2. Choose transport: stdio for local single-user processes, streamable HTTP for remote/shared servers; confirm the current spec version and SDK against official documentation.
3. Define each tool with JSON Schema input, clear descriptions, and annotations for read-only or destructive behavior where the SDK supports it.
4. For remote servers, implement authentication (OAuth per the spec or scoped tokens from a secret store), per-tool authorization and rate limits; never log tokens.
5. Return bounded, structured results and proper error responses (`isError`) rather than throwing raw exceptions.
6. Test with an MCP inspector and a scripted client: list tools, call each with valid, invalid and oversized input, and check the timeout behavior.
7. For third-party servers, read the source and every tool description yourself; look for tools that fetch URLs, run shell, or embed instructions in descriptions (tool poisoning).
8. Document the config (command, args, env var names only), least-privilege scopes and the update/pinning policy.

## Output
Working MCP server or client config, tool catalog table (name, inputs, side effects, auth scope), test transcript and a risk notes list.

## Verify
- The inspector lists every tool and each call returns schema-valid output.
- Unauthorized and malformed requests are refused without side effects.
- No secret value appears in config files, logs or tool results.
