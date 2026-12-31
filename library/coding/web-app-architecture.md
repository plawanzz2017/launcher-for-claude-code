---
name: web-app-architecture
group: web-development-ui-ux
description: "Design the architecture of a web application: rendering model, components, API and auth approach, data flow, performance budgets and deployment layout, recorded as diagrams and decision records."
keywords_th: ["ออกแบบสถาปัตยกรรมเว็บแอป", "โครงสร้างระบบเว็บ", "เลือก SSR หรือ SPA", "แยกส่วนหน้าบ้านหลังบ้าน", "วางโครงเว็บแอปใหม่", "ออกแบบ API และฐานข้อมูล", "บันทึกการตัดสินใจทางเทคนิค"]
keywords_en: ["C4 model", "architecture decision record", "SSR vs SPA", "Core Web Vitals budget", "session auth", "API boundary", "deployment topology", "quality attributes"]
related: ["software-architecture", "system-design", "api-design", "frontend-development"]
defers_to: ["engineering-core", "ports"]
---
# web-app-architecture

## When to use
- Starting a new web application and choosing between server rendering, static generation and a client-side SPA.
- Splitting an existing monolith into frontend, API and data layers and deciding the boundaries.
- Writing the architecture section of a design document that reviewers must approve before coding.

## When NOT to use
- Designing only the endpoint contracts and schemas: use `api-design`.
- Pure schema work on tables and indexes: use `database-design`.

## Procedure
1. List functional scope and measurable quality attributes: expected users, latency target at p95, availability, data sensitivity, supported devices and browsers.
2. Choose the rendering model per page type (SSR, SSG, CSR) based on SEO needs, personalization and caching; justify each choice.
3. Draw C4 diagrams at context, container and component level, showing browser, frontend server, API, database, cache and external services.
4. Define the API style (REST, GraphQL or RPC), versioning and error format, and where validation and authorization are enforced; authorization must live on the server.
5. Decide the authentication approach: server-side sessions with httpOnly, Secure, SameSite cookies plus CSRF protection, or tokens, with the trade-offs stated.
6. Set performance budgets such as the Core Web Vitals thresholds (LCP at or below 2.5 s, INP at or below 200 ms, CLS at or below 0.1) and a JS bundle size limit, and name the caching layers.
7. Specify the environments and deployment layout; request ports from the registry rather than choosing them, and keep local-only services bound to 127.0.0.1.
8. Record each significant choice as an ADR with context, options, decision and consequences.

## Output
Architecture document containing C4 diagrams, ADRs, an API boundary table, the auth and caching design, performance budgets and a risk list.

## Verify
- Every stated quality attribute maps to at least one design element that can be tested.
- Each diagram arrow has a defined protocol, owner and failure behavior.
- Budgets are measurable with a named tool and the design meets WCAG 2.2 AA keyboard and contrast requirements.
