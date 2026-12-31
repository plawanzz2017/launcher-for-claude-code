---
name: web-performance
group: web-development-ui-ux
description: "Measure and improve page speed against Core Web Vitals (LCP, INP, CLS): bundle size, images, fonts, caching, rendering. Use when a page is slow or a speed budget must be met."
keywords_th: ["เว็บช้า", "ความเร็วเว็บ", "core web vitals", "ลดขนาด bundle", "โหลดหน้าเร็วขึ้น", "lighthouse", "เพิ่มความเร็วรูปภาพ"]
keywords_en: ["core web vitals", "lcp inp cls", "lighthouse", "bundle size", "lazy loading", "page speed", "performance budget"]
related: ["performance-optimization", "load-testing", "nextjs-development", "frontend-debugging"]
---
# web-performance

## When to use
- A page scores poorly on LCP, INP or CLS, or users report slow loads.
- Setting a performance budget before a release.
- Investigating a regression after adding a library, font or image set.

## When NOT to use
- Server or database throughput under many users: use `load-testing`.
- Slow SQL or backend code: use `performance-optimization`.

## Procedure
1. Baseline first: Lighthouse (lab) on a throttled mobile profile and, if available, field data (CrUX or RUM). Targets at the 75th percentile: LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less.
2. Repeat each measurement at least 4 times and report mean, standard deviation and n; if the spread exceeds the effect, stop tuning that knob.
3. Identify the LCP element and its load chain in the network waterfall; preload it and avoid lazy-loading it.
4. Images: modern formats, correct `srcset`/`sizes`, explicit width and height to prevent CLS.
5. JavaScript: inspect the bundle with an analyzer, split by route, remove unused dependencies, defer third-party scripts; find long tasks over 50 ms in the Performance panel for INP.
6. Fonts: `font-display`, subset, preload only the critical file.
7. Set cache headers (immutable for hashed assets) and compression.
8. Re-measure under identical conditions and compare to baseline.

## Output
Before/after table (metric, mean, sd, n), list of changes applied, and a budget proposal.

## Verify
- Before and after used the same device profile, throttling and URL.
- Improvement exceeds the measured run-to-run spread.
- No layout shift or functional regression appears in the final build.
