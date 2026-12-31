---
name: data-visualization
group: business-intelligence-analytics
description: "Choose and design charts that match the question and data type, with honest scales, labels and colour. Pick it for chart selection and critique, not for building a full dashboard."
keywords_th: ["เลือกกราฟ", "ออกแบบกราฟ", "แสดงข้อมูลด้วยภาพ", "กราฟเส้นหรือแท่ง", "สีสำหรับคนตาบอดสี", "ตรวจกราฟที่ทำให้เข้าใจผิด", "ทำชาร์ตนำเสนอ"]
keywords_en: ["chart selection", "misleading axis", "colorblind-safe palette", "small multiples", "visual encoding", "data-ink ratio", "annotation", "bar vs line"]
related: ["dashboard-builder", "chart-generator", "data-storytelling", "infographic-creator"]
---
# data-visualization

## When to use
- You have a table and must pick the chart that answers a specific comparison, trend, distribution or relationship question.
- An existing chart is cluttered or misleading (truncated bars, dual axes, rainbow colours) and needs a review.
- A report needs consistent chart style: fonts, number formats, palette, annotations.

## When NOT to use
- Assembling a multi-KPI screen with filters and refresh: use `dashboard-builder`.
- Writing the narrative around charts: use `data-storytelling`.

## Procedure
1. State the question in one sentence and the data types (categorical, ordinal, temporal, quantitative) and grain.
2. Map question to form: comparison to bars, trend to lines, distribution to histogram or box plot, relationship to scatter, part-to-whole to stacked bar (pie only for two or three parts).
3. Set scales honestly: bars start at zero; lines may use a non-zero baseline if stated; avoid dual axes unless units are explained; use log scales only with a labelled axis.
4. Reduce clutter: sort categories by value, direct-label instead of legends, drop gridlines and 3D effects.
5. Apply colour with purpose: sequential for magnitude, diverging around a meaningful midpoint, categorical limited to about six; check colour-vision-deficiency safety and greyscale legibility.
6. Write an action title stating the finding, with units, period, source and any filters in the subtitle or footnote.
7. Handle small samples and missing data visibly (show n, mark gaps, never silently interpolate).
8. Export at the target size and test readability at that size.

## Output
The chart file(s) plus a short design note: question, chart choice rationale, data source and transformations, and caveats.

## Verify
- Plotted values equal the source table for at least three spot-checked points.
- Axis baseline, units and period are labelled and not misleading.
- The chart remains readable in greyscale and at final display size.
