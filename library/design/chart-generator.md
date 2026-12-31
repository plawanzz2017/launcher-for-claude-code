---
name: chart-generator
group: presentation-visualization
description: "Builds a single accurate chart (bar, line, scatter, histogram) from a data table for slides or reports, with source note. Pick it when one chart must be made and checked."
keywords_th: ["สร้างกราฟ", "ทำกราฟ", "กราฟแท่ง", "กราฟเส้น", "แผนภูมิ", "กราฟจากตาราง", "ทำชาร์ต"]
keywords_en: ["bar chart", "line chart", "scatter plot", "histogram", "plot data", "matplotlib chart", "chart from table"]
related: ["data-visualization", "dashboard-builder", "infographic-creator", "data-storytelling"]
---
# chart-generator

## When to use
- A monthly revenue table must become a line chart for a board deck.
- You must choose between bar, stacked bar, line or scatter for a given comparison.
- A native Excel or matplotlib chart needs a title, units and a source note.

## When NOT to use
- Multi-chart interactive dashboards: use `dashboard-builder`.
- Narrative-first visuals mixing icons and text: use `infographic-creator`.

## Procedure
1. Write the single message as a sentence title (e.g. "Q3 margin fell 2.1 pts") and name the audience.
2. Profile the data: column types, nulls, duplicates, units, time grain, as-of date; confirm the source.
3. Map question to chart: comparison to sorted bar, trend to line, distribution to histogram or box, relationship to scatter. Avoid 3D, dual axes, and pies above 5 slices.
4. Set axes: bars start at zero; a truncated line axis must be labelled; consistent units and thousand separators.
5. Limit to 5 series, use a colour-blind-safe palette (Okabe-Ito), direct-label lines instead of a legend where possible.
6. Recompute plotted values from the source: totals, shares sum to 100%, growth = (end - start) / start.
7. Export PNG at 200 dpi or more with fonts of 14 pt or larger for slides; keep the data file beside it.
8. Add a footer: source, as-of date, any filters or exclusions.

## Output
Chart image (PNG or native chart object), the script or sheet that produced it, the underlying data file, and a source note with exclusions.

## Verify
- Spot-check three plotted points against the raw table.
- Confirm axis baseline, units and period labels match the title claim.
- Check readability at projected size and in greyscale.
