---
name: bpmn-generator
group: project-workflow-automation
description: "Generate valid BPMN 2.0 XML (with diagram interchange) from a process description, ready to open in a BPMN editor. Pick it when you need an importable .bpmn file, not just a sketch."
keywords_th: ["สร้างไฟล์ bpmn", "แปลงเป็น bpmn", "ผัง bpmn", "เขียน bpmn xml", "แผนภาพ bpmn", "นำเข้า bpmn"]
keywords_en: ["BPMN 2.0 XML", "bpmn file", "sequenceFlow", "exclusive gateway", "bpmndi", "camunda modeler", "process to diagram"]
related: ["business-process-modeling", "diagram-generator", "workflow-design", "workflow-automation"]
---
# bpmn-generator

## When to use
- Turning a written process description into an importable .bpmn file.
- Converting an existing flowchart into BPMN 2.0 with correct gateways and events.
- Fixing a .bpmn file that fails to import or renders without shapes.

## When NOT to use
- Process is still unclear and needs interviews and analysis: use `business-process-modeling`.
- A generic non-BPMN diagram is wanted: use `diagram-generator`.

## Procedure
1. Extract actors, tasks, decisions, events and data from the description; list assumptions and ask on missing branches.
2. Choose element types: userTask, serviceTask, manualTask, businessRuleTask, subProcess; startEvent and endEvent; exclusiveGateway, parallelGateway, inclusiveGateway.
3. Assign unique, XML-valid IDs (must not start with a digit) and keep names human readable.
4. Write the bpmn:definitions root with the OMG BPMN 2.0 model namespaces, then bpmn:process (or collaboration with participants and lanes).
5. Add bpmn:sequenceFlow with sourceRef/targetRef; give gateway outflows names and conditionExpression, plus a default flow where needed.
6. Add bpmndi:BPMNDiagram with a BPMNShape (dc:Bounds) per node and a BPMNEdge (di:waypoint) per flow, laid out left to right with no overlaps.
7. Check well-formedness with an XML parser and that each split gateway has a matching join where the logic requires one.
8. Import into the user's BPMN editor and confirm it renders; do not claim a specific editor is available.

## Output
A .bpmn XML file plus a short table mapping each element ID to its source step and the list of assumptions.

## Verify
- XML parses and every sourceRef/targetRef resolves to an existing ID.
- Every node has a BPMNShape and every flow has a BPMNEdge.
- Each path from the start event reaches an end event; no orphan nodes.
