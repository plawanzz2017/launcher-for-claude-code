---
name: timeline-designer
group: presentation-visualization
description: "Lays out dated events, project milestones or roadmaps as a to-scale timeline slide or image with phases and sources. Pick it for history, roadmap or milestone visuals."
keywords_th: ["ทำไทม์ไลน์", "ไทม์ไลน์โครงการ", "เส้นเวลา", "แผนงานตามเวลา", "โรดแมป", "ลำดับเหตุการณ์", "จุดสำคัญโครงการ"]
keywords_en: ["timeline", "roadmap", "milestone chart", "project timeline", "chronology", "history timeline", "phase plan"]
related: ["gantt-scheduling", "milestone-tracking", "project-planning", "chart-generator"]
defers_to: ["worklog"]
---
# timeline-designer

## When to use
- A product roadmap with quarterly releases must be shown on one slide.
- A company history from founding to today needs a dated timeline.
- Project milestones and phase gates must be presented to a steering committee.

## When NOT to use
- Task dependencies, durations and critical path: use `gantt-scheduling`.
- Tracking status of milestones over time: use `milestone-tracking`.

## Procedure
1. Collect events as a table: date (ISO 8601), label, category, source; flag uncertain dates as approximate.
2. Verify chronology: sort by date, check no event precedes its dependency, confirm time zone and fiscal-versus-calendar year.
3. Decide scale: linear time when gaps matter; ordinal spacing only if labelled as not to scale.
4. Group into phases or swimlanes (e.g. product, legal, marketing) and cap at about 12 labelled markers per slide.
5. Place labels alternately above and below the axis to avoid overlap; keep labels to 6 words or fewer.
6. Mark today with a vertical line, completed items filled and planned items outlined, and legend the encoding.
7. Build as vector shapes or SVG, export PNG, and use dates in one consistent format (and Buddhist Era versus Gregorian stated explicitly for Thai audiences).

## Output
Timeline slide or image, the event table (CSV or sheet) with sources, and a note of approximate or assumed dates.

## Verify
- Every marker's position and label match its date in the event table.
- Elapsed spans between markers are proportional if the axis is declared linear.
- No overlapping or clipped labels at projected size.
