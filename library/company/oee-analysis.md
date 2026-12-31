---
name: oee-analysis
group: manufacturing-supply-chain
description: "Compute OEE as availability x performance x quality from machine counts and times, rank the six big losses, and propose targeted fixes. Pick it for line efficiency reviews."
keywords_th: ["คำนวณ OEE", "ประสิทธิผลโดยรวมของเครื่องจักร", "ความพร้อมใช้งาน", "ประสิทธิภาพเครื่องจักร", "ของเสียและงานซ่อม", "สูญเสียหกประการ"]
keywords_en: ["overall equipment effectiveness", "availability performance quality", "six big losses", "ideal cycle time", "TEEP", "line efficiency"]
related: ["downtime-analysis", "yield-analysis", "lean-manufacturing", "spc-analysis"]
---
# oee-analysis

## When to use
- Management wants an OEE baseline per machine or line from MES, PLC or manual shift logs.
- OEE is low and you must find whether availability, speed or quality is the main loss.
- Comparing shifts, products or machines on one consistent definition.

## When NOT to use
- Detailed stop-event root causes and MTBF/MTTR: use `downtime-analysis`.
- Process capability or control charts on a quality characteristic: use `spc-analysis`.

## Procedure
1. Fix definitions with the user: planned production time (what is excluded as planned stops), and the ideal cycle time source (nameplate versus demonstrated best). Record both.
2. Collect per shift: planned time, stop minutes with reasons, total count, good count, product run.
3. Availability = run time / planned production time.
4. Performance = (ideal cycle time x total count) / run time. It must not exceed 100%; if it does, the ideal cycle time is wrong or counts are inflated.
5. Quality = good count / total count, with rework counted as not good on first pass.
6. OEE = A x P x Q. Aggregate across periods by summing times and counts first, not by averaging percentages.
7. Map losses to the six big losses (breakdowns, setup and adjustment, minor stops, reduced speed, startup rejects, production rejects) and rank by minutes lost.
8. Propose actions on the largest loss and estimate the OEE gain if it halves.

## Output
A table of A, P, Q and OEE per machine and shift, a ranked loss breakdown, a list of data caveats, and prioritized improvement actions.

## Verify
- OEE equals the product of the three factors for each row.
- Run time plus stop time equals planned production time.
- Performance is at most 100% and the ideal cycle time source is documented.
