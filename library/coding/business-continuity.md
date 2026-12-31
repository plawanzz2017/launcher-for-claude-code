---
name: business-continuity
group: cybersecurity-it-infrastructure
description: "Create or review a business continuity plan using a business impact analysis, MTPD/RTO targets and ISO 22301 practices. Use to keep critical processes running through disruption."
keywords_th: ["ความต่อเนื่องทางธุรกิจ", "BCP", "วิเคราะห์ผลกระทบทางธุรกิจ", "BIA", "แผนรับมือเหตุขัดข้อง", "กระบวนการสำคัญ", "ซ้อมแผน tabletop"]
keywords_en: ["business impact analysis", "MTPD", "ISO 22301", "continuity plan", "tabletop exercise", "critical processes", "workaround procedures", "crisis communication"]
related: ["disaster-recovery", "risk-register", "backup-strategy", "incident-response"]
---
# business-continuity

## When to use
- The organization has no business impact analysis and needs to rank which processes must resume first.
- An ISO 22301 or customer audit requires a documented, tested continuity plan.
- A supplier, staff or site loss scenario must be turned into manual workarounds and communication steps.

## When NOT to use
- Technical recovery of servers and data: use `disaster-recovery`.
- Maintaining the enterprise risk list only: use `risk-register`.

## Procedure
1. Confirm scope, sponsor and authorization to interview process owners; define the in-scope sites and services.
2. Run the BIA: for each process record impact over time (financial, legal, safety, reputation), the Maximum Tolerable Period of Disruption and the minimum service level.
3. Derive RTO per process as less than the MTPD, and list dependencies: IT systems, people, suppliers, facilities, data.
4. Identify single points of failure and compare current IT recovery capability with each process RTO.
5. Define strategies: manual workaround, alternate site or remote work, supplier substitution, and stock of critical items.
6. Write response procedures: activation criteria, roles and deputies, crisis communication tree for staff, customers and regulators.
7. Exercise the plan with a tabletop scenario, log issues and assign owners with deadlines.

## Output
A continuity plan containing the BIA table (process, MTPD, RTO, dependencies), strategies, activation and communication procedures, and an exercise report with action items.

## Verify
- Every critical process has a named owner and a deputy.
- Process RTOs are consistent with the IT recovery targets, or the gap is flagged.
- Contact lists were validated within the last review cycle.
