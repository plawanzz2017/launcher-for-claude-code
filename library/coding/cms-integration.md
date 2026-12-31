---
name: cms-integration
group: web-development-ui-ux
description: "Connect a website to a CMS (headless or traditional): content models, API fetching, previews, webhooks, media and localization. Use when editors must manage content shown on the site."
keywords_th: ["เชื่อมต่อ cms", "headless cms", "จัดการเนื้อหาเว็บ", "content model", "preview ร่างบทความ", "webhook อัปเดตเนื้อหา", "wordpress api"]
keywords_en: ["headless cms", "content modeling", "graphql rest cms", "draft preview", "webhook revalidation", "contentful strapi", "rich text rendering"]
related: ["nextjs-development", "api-integration", "web-api-integration", "seo-optimization"]
---
# cms-integration

## When to use
- Wiring a Next.js or other frontend to a headless CMS such as Strapi, Contentful or WordPress REST.
- Designing content types so editors can update pages without developers.
- Fixing stale content, broken previews or missing images after publish.

## When NOT to use
- Building the page components themselves: use `nextjs-development`.
- Pure SEO tag auditing: use `seo-optimization`.

## Procedure
1. Confirm which CMS and API (REST or GraphQL) is used and read its current docs for auth, pagination and rate limits.
2. Model content: types, required fields, references, slugs and locale fields (th/en); keep presentation out of content.
3. Write one typed data-access layer that fetches and maps CMS responses into app types; validate with a schema so missing fields fail loudly.
4. Keep API tokens server-side with read-only scope, loaded from environment variables.
5. Rendering strategy: static or incremental generation for stable pages; on publish, a CMS webhook calls a protected endpoint that revalidates the affected paths.
6. Preview: a draft mode that fetches unpublished entries, gated by a secret and never cached publicly.
7. Rich text: render through a safe renderer and sanitize any HTML; configure allowed image hosts and responsive sizes.
8. Handle pagination, empty fields, deleted references and API downtime with a fallback.

## Output
Data-access module, content model spec, webhook and preview endpoints, and an editor workflow note (create, preview, publish).

## Verify
- Publishing an entry updates the live page without a redeploy within the expected time.
- Draft content is not reachable from public URLs.
- A missing or renamed CMS field triggers a clear validation error, not a blank page.
