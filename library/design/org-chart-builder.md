---
name: org-chart-builder
group: presentation-visualization
description: "Builds an organization chart from a roster of names, titles and reporting lines, checking hierarchy integrity and exporting editable slides or SVG. Pick it for reporting structure visuals."
keywords_th: ["ทำผังองค์กร", "โครงสร้างองค์กร", "แผนผังองค์กร", "สายการบังคับบัญชา", "ผังหน่วยงาน", "org chart", "ผู้บริหารและทีม"]
keywords_en: ["org chart", "organization chart", "reporting lines", "company hierarchy", "team structure", "headcount chart", "manager tree"]
related: ["organization-design", "diagram-generator", "workforce-planning", "slide-design"]
---
# org-chart-builder

## When to use
- A roster export (employee ID, title, manager ID) must become a department org chart.
- A reorganization proposal needs before and after structure slides.
- Leadership wants a one-page view of executives and their direct reports.

## When NOT to use
- Redesigning spans, layers or roles: use `organization-design`.
- Planning headcount over time: use `workforce-planning`.

## Procedure
1. Load the roster with columns employee_id, name, title, manager_id, unit, and agree on the as-of date; treat personal data as confidential.
2. Validate the tree: exactly one root, every manager_id exists, no cycles, no employee as own manager; list dotted-line or vacant roles separately.
3. Compute span of control (direct reports per manager) and depth; flag managers above about 10 reports or chains deeper than 6 levels for review.
4. Choose layout: top-down for up to 3 levels, horizontal or stacked-leaf layout for wide teams; split into sub-charts per division beyond about 25 boxes.
5. Make boxes uniform: name, title, optional unit; solid lines for direct reporting, dashed for dotted line, hollow box for vacancy.
6. Generate with Graphviz, Mermaid or slide shapes, and align siblings on one row with equal spacing.
7. Export editable PPTX or SVG plus PDF, and put the as-of date in the footer.

## Output
Org chart file(s), the cleaned roster used, and an issues list (missing managers, vacancies, over-wide spans).

## Verify
- Box count equals roster row count, including vacancies.
- Each line connects the right person to the manager_id in the roster.
- Names and titles match the source with no truncation.
