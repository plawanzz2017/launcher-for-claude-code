---
name: healthcare-workflow
group: healthcare-life-sciences
description: "Maps and improves clinical and administrative workflows (triage, referral, handoff, lab ordering) with swimlanes, wait-time metrics, data-exchange points and privacy controls. Pick it for care-process design."
keywords_th: ["ขั้นตอนงานโรงพยาบาล", "ผังกระบวนการคลินิก", "ลดเวลารอคิว", "ระบบส่งต่อผู้ป่วย", "การส่งเวร", "ออกแบบ workflow ห้องตรวจ", "PDPA ข้อมูลสุขภาพ"]
keywords_en: ["clinical workflow", "patient flow", "swimlane diagram", "SBAR handoff", "HL7 FHIR", "queue wait time", "referral process", "care pathway"]
related: ["business-process-modeling", "bpmn-generator", "process-optimization", "workflow-design"]
---
# healthcare-workflow

## When to use
- A clinic wants its outpatient flow (registration to pharmacy) mapped and bottlenecks found.
- A hospital unit needs a standard shift handoff or referral procedure documented.
- A developer needs to know which workflow steps exchange data (orders, results) before designing an HL7 v2 or FHIR integration.

## When NOT to use
- Generic non-clinical process diagramming: use `business-process-modeling`.
- Producing the BPMN file itself: use `bpmn-generator`.

## Procedure
1. Define scope, start and end events, and the roles involved (nurse, physician, pharmacist, registrar, patient); gather the process from staff interviews or logs, not assumption.
2. Draw a swimlane map per role with decision points, handoffs and the system used at each step.
3. Time each step from timestamps (arrival, triage, seen, result, discharge); report median and 90th percentile, not only the mean.
4. Check flow with Little's law, WIP = arrival rate x time in system, to see whether observed queues are consistent with the data.
5. Mark every handoff and add a structured format such as SBAR; mark where identity is verified with two identifiers.
6. List data elements moving between systems and the standard used (HL7 v2 message type or FHIR resource); confirm the local system's supported versions.
7. Mark personal-data touchpoints and the access control and retention rule, with Thai PDPA applicable and any other regime to be confirmed by the organization's legal or privacy officer.
8. Propose changes with expected effect and a pilot measure.

## Output
Swimlane diagram description, step-time table, bottleneck list, handoff and data-exchange inventory, and a prioritized change proposal.

## Verify
- Every step has an owner and an exit condition.
- Times come from named data with sample size.
- No path leaves a patient without a defined next step.

## Limits
This is process analysis and not medical or legal advice. Clinical safety, privacy compliance and any change to care delivery need review by qualified clinical leadership and the privacy officer.
