---
name: diagram-generator
group: presentation-visualization
description: "Creates flowcharts, sequence, architecture and relationship diagrams from a text description using Mermaid, PlantUML or Graphviz code. Pick it when structure or flow must be drawn and exported."
keywords_th: ["วาดไดอะแกรม", "แผนผังขั้นตอน", "ผังงาน", "โฟลว์ชาร์ต", "แผนผังระบบ", "ผัง sequence", "ทำ diagram"]
keywords_en: ["flowchart", "mermaid diagram", "plantuml", "sequence diagram", "architecture diagram", "graphviz", "ER diagram"]
related: ["bpmn-generator", "software-architecture", "business-process-modeling", "network-design"]
---
# diagram-generator

## When to use
- A login or checkout flow must be drawn as a sequence diagram for a design review.
- A system's components and data stores need an architecture diagram for a slide.
- Database tables and keys need an ER diagram generated from a schema description.

## When NOT to use
- Formal BPMN 2.0 process models with pools and lanes: use `bpmn-generator`.
- Org reporting lines: use `org-chart-builder`.

## Procedure
1. Fix the diagram's question ("who calls whom", "what happens next", "what owns what") and pick the type: flowchart, sequence, component, ER or state.
2. List nodes and edges in plain text first; give every node one noun label and every edge a verb or condition.
3. Check structure: one start and at least one end in flows, every decision has labelled exits (Yes/No), no orphan nodes, no crossing cycles without reason.
4. Write the code (Mermaid, PlantUML or Graphviz DOT) with consistent shapes: rectangle process, diamond decision, cylinder datastore.
5. Limit to about 15 nodes per diagram; split into a parent and child diagrams otherwise.
6. Render to SVG, plus PNG at 2x for slides; use a layout direction (LR or TB) that fits the slide aspect ratio.
7. Keep font 12 pt or larger after scaling and use colour only to mark one category, with a legend.

## Output
Diagram source code file, rendered SVG and PNG, and a short legend or assumptions note listing anything inferred.

## Verify
- The code renders without syntax errors.
- Every step in the original description appears exactly once as a node or edge.
- A reader who has not seen the text can trace the flow from start to end.
