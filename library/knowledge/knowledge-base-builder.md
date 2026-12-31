---
name: knowledge-base-builder
group: research-knowledge-management
description: "Design and populate an internal knowledge base: taxonomy, article templates, ownership, review cycles, and retrieval testing. Pick it when scattered documents must become a maintained, findable KB."
keywords_th: ["สร้างฐานความรู้", "คลังความรู้", "จัดหมวดหมู่เอกสาร", "บทความความรู้", "วงจรทบทวนเนื้อหา", "wiki องค์กร", "FAQ ภายใน"]
keywords_en: ["knowledge base", "taxonomy design", "article template", "content audit", "information architecture", "KB governance", "internal wiki", "knowledge management"]
related: ["knowledge-retrieval", "rag-builder", "document-indexing", "knowledge-graph"]
---
# knowledge-base-builder

## When to use
- Support or operations staff keep re-answering the same questions that live in scattered files and chats.
- A wiki has outdated, duplicate pages and no owner for any of them.
- You need a curated corpus as the source for a retrieval-based assistant.

## When NOT to use
- Only building the search index or embedding pipeline: use `document-indexing` or `rag-builder`.
- Modeling entities and relations as a graph: use `knowledge-graph`.

## Procedure
1. Identify the audiences and top tasks by reviewing ticket logs, search queries, and interviews. List the 30-50 questions the KB must answer.
2. Run a content audit on the existing material: location, owner, last updated, duplicates, and a keep, merge, rewrite, or retire decision for each.
3. Design the taxonomy: 2-3 levels maximum, controlled vocabulary for tags, and a naming convention. Test it by card sorting with real users.
4. Define one article template: title phrased as a question or task, scope, prerequisites, steps, expected result, related links, owner, last-reviewed date, source reference.
5. Write or migrate articles, keeping one fact in one place and linking rather than copying. Mark confidential content with an access level.
6. Assign owners and a review cycle (for example 6 or 12 months by risk), and add an expiry flag for time-sensitive content.
7. Test retrieval with the question list: does each question reach the right article in the top 3 results?
8. Set up feedback capture and metrics such as zero-result searches and stale-article count.

## Output
A taxonomy document, article template, audit spreadsheet with decisions, the migrated article set, and a governance page.

## Verify
- Every article has an owner, a review date, and a source reference.
- At least 90% of the test questions reach the right article in the top 3 results, or the gap list is documented.
- No duplicate or contradictory articles remain for the same topic.
