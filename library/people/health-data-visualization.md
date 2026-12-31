---
name: health-data-visualization
group: healthcare-life-sciences
description: "Designs honest charts of health data such as rates, trends and cohort outcomes, with correct denominators, intervals and small-count suppression. Use when presenting authorized health statistics."
keywords_th: ["แผนภูมิข้อมูลสุขภาพ", "กราฟข้อมูลสาธารณสุข", "แดชบอร์ดสุขภาพ", "แสดงผลอัตราป่วย", "กราฟแนวโน้มโรค", "ภาพข้อมูลทางการแพทย์", "ชาร์ตผลการรักษา"]
keywords_en: ["health dashboard", "incidence rate chart", "epidemic curve", "age-standardized rate", "confidence interval plot", "small number suppression"]
related: ["data-visualization", "chart-generator", "public-health-analysis", "dashboard-builder"]
---
# health-data-visualization

## When to use
- Plotting monthly dengue cases per 100,000 population by province with uncertainty.
- Building a clinic dashboard of wait times and readmission rates from de-identified data.
- Showing treatment-arm outcomes with risk differences and 95% confidence intervals for a report.

## When NOT to use
- Statistical modeling or hypothesis testing itself: use `biostatistics`.
- Generic business charts with no health data concerns: use `chart-generator`.

## Procedure
1. Confirm the question, audience, data source, and permission to use the data; verify it is de-identified or aggregated.
2. Define each measure: numerator, denominator, time window, population source. Rate = events / population at risk x multiplier (for example 100,000).
3. Choose the encoding: line for trends, epidemic curve (histogram by onset date) for outbreaks, dot plot with CI for group comparisons, forest plot for effect sizes, map only with normalized rates, not raw counts.
4. Compare groups with different age structures only after age standardization, naming the standard population used; confirm which.
5. Show uncertainty (95% CI or prediction band) and the n behind each point; start bar axes at zero.
6. Suppress or aggregate cells below the threshold set by the data owner's policy (ask for it; do not assume a number).
7. Check color-blind safe palette, units, labelled axes, and a caption stating source, date range and exclusions.

## Output
Chart specification or code, plus caption text, data definitions, and suppression notes.

## Verify
- Recompute two plotted values by hand from the raw counts and denominators.
- No cell below the suppression threshold and no re-identifiable subgroup appears.
- Axis scale and baseline do not exaggerate the difference.

## Limits
This is a visualization aid, not clinical or public-health advice. Interpretation and publication need review by an epidemiologist or the data owner.
