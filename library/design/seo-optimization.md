---
name: seo-optimization
group: web-development-ui-ux
description: "Technical on-page SEO for websites: titles, meta, canonical, sitemap, robots, structured data, hreflang and crawlability. Use when a site must be indexed correctly or rankings drop."
keywords_th: ["seo เว็บไซต์", "ติดอันดับ google", "sitemap", "meta tag", "structured data", "เว็บไม่ติด index", "canonical"]
keywords_en: ["technical seo", "canonical tag", "robots.txt", "sitemap.xml", "json-ld schema", "hreflang", "search console"]
related: ["seo-content", "keyword-research", "web-analytics", "web-performance"]
---
# seo-optimization

## When to use
- Launching a site or section and needing crawl and index readiness.
- Pages are missing from Google, show wrong titles or duplicate-content warnings.
- Adding structured data or Thai/English alternate versions.

## When NOT to use
- Writing or rewriting article copy: use `seo-content`.
- Choosing target queries: use `keyword-research`.

## Procedure
1. Crawl the site (or inspect URLs in Search Console) and list status codes, redirects, noindex tags and canonical targets.
2. Check `robots.txt` does not block needed paths or CSS/JS, and that it references the sitemap.
3. Generate `sitemap.xml` with canonical, indexable URLs only; confirm `lastmod` is truthful.
4. Ensure each page has a unique `title`, meta description, one `h1`, and a self-referencing `rel=canonical`; handle query-string and trailing-slash duplicates.
5. For multilingual pages (th/en) add reciprocal `hreflang` tags including `x-default` where appropriate.
6. Add JSON-LD structured data matching visible content and validate with Google's Rich Results Test; do not mark up content users cannot see.
7. Confirm key content is present in rendered HTML (view source vs rendered DOM) and Open Graph tags exist.
8. Check Core Web Vitals via `web-performance` findings.

## Output
Audit table (URL, issue, impact, fix) plus the corrected tags, sitemap and structured data snippets.

## Verify
- URL Inspection shows the page as indexable with the intended canonical.
- Structured data validates with no errors and matches on-page content.
- Every sitemap URL returns 200 and none is noindex or redirected.
