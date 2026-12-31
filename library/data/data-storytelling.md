---
name: data-storytelling
group: business-intelligence-analytics
description: "Turn analysis results into a narrative with a clear question, key insight, supporting charts and a call to action. Pick it when numbers must persuade a non-technical audience."
keywords_th: ["เล่าเรื่องด้วยข้อมูล", "สื่อสารข้อมูล", "นำเสนอข้อมูลให้เข้าใจง่าย", "สรุปประเด็นจากข้อมูล", "storyline", "อินไซต์"]
keywords_en: ["narrative arc", "insight communication", "so-what", "chart annotation", "audience framing", "story structure"]
related: ["executive-reporting", "data-visualization", "infographic-creator", "chart-generator"]
---
# data-storytelling

## When to use
- An analysis is finished but stakeholders do not act because the message is buried in tables.
- You must present one key finding and the recommended action to non-technical leaders.
- A sequence of charts needs a logical flow rather than a data dump.

## When NOT to use
- Exploratory analysis with no conclusion yet: use `statistical-analysis`.
- Only choosing a chart type or styling a dashboard: use `dashboard-builder`.

## Procedure
1. Name the audience, the decision they own, and the single question the story answers.
2. Verify the numbers first: KPI definitions, source, period, and sample size must be settled before any narrative is written.
3. Extract the one main insight and at most three supporting points; test each with "so what?" until it implies an action.
4. Structure as context, tension (what changed or is at risk), evidence, resolution (recommendation, expected impact, owner).
5. Pick one chart per point: line for trend, bar for comparison, waterfall for bridge between two values; title each chart with the takeaway sentence.
6. Annotate the exact point that matters, mute everything else, keep the same scale and colour meaning throughout.
7. State uncertainty honestly: ranges, small samples, correlation not causation, and what was excluded.

## Output
A story outline (question, headline, 3 supporting points, recommendation), annotated charts with takeaway titles, and a short caveats note.

## Verify
- Every number in the text matches the chart and the source data.
- The headline remains true when the chart axes and filters are inspected; nothing is cherry-picked by period.
- A reader skimming only chart titles still gets the recommendation.
