---
name: downtime-analysis
group: manufacturing-supply-chain
description: "Analyze machine stop events by reason, duration and frequency with Pareto, MTBF and MTTR to find the biggest availability losses. Pick it when stops, not speed or quality, are the problem."
keywords_th: ["วิเคราะห์เครื่องจักรหยุด", "เวลาหยุดเครื่อง", "สาเหตุการหยุด", "MTBF MTTR", "พาเรโตเวลาสูญเสีย", "หยุดเครื่องเล็กๆ"]
keywords_en: ["machine downtime Pareto", "MTBF", "MTTR", "stop reason codes", "micro-stops", "unplanned stoppage"]
related: ["oee-analysis", "maintenance-planning", "predictive-maintenance", "root-cause-analysis"]
---
# downtime-analysis

## When to use
- A line loses output to stops and you need to know which reasons and machines cost the most minutes.
- Maintenance wants MTBF and MTTR per asset to plan spares or preventive work.
- Stop reason codes are inconsistent and need to be cleaned before any improvement project.

## When NOT to use
- Overall efficiency split into speed and quality losses too: use `oee-analysis`.
- Designing the maintenance schedule itself: use `maintenance-planning`.

## Procedure
1. Load stop events (machine, start, end, reason, shift) from MES, PLC logs or paper sheets. Confirm timestamp time zone and the minimum stop length counted (micro-stop threshold).
2. Clean: remove overlapping events on the same machine, split events that cross shift boundaries, fill missing reasons as an explicit category, not a guess.
3. Separate planned stops (changeover, breaks, planned maintenance) from unplanned stops using the agreed definition.
4. Build a reason hierarchy (for example equipment, material, people, external) and a Pareto by total minutes and by event count; mark the cumulative 80%.
5. MTBF = operating time / number of failures. MTTR = total repair time / number of repairs. Inherent availability = MTBF / (MTBF + MTTR).
6. Look at distributions, not only averages: many short stops and few long ones need different fixes.
7. Trend by shift, product and week to find patterns, then hand top reasons to root-cause work.
8. Estimate recoverable output = minutes saved x ideal rate.

## Output
A stop-event summary (Pareto by reason and machine, MTBF, MTTR, trend), a data-quality note, and the top three loss targets with estimated recoverable output.

## Verify
- Total stop minutes plus run time does not exceed scheduled time for any machine.
- No overlapping events remain after cleaning.
- Pareto totals equal the sum of all cleaned events.
