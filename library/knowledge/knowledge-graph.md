---
name: knowledge-graph
group: research-knowledge-management
description: "Model entities and relations into a knowledge graph with ontology, identifiers, entity resolution, provenance, and queries (SPARQL/Cypher). Pick it when relationships matter more than documents."
keywords_th: ["กราฟความรู้", "ออนโทโลจี", "เอนทิตีและความสัมพันธ์", "ผสานเอนทิตีซ้ำ", "แบบจำลองกราฟ", "คิวรีกราฟ", "เชื่อมโยงข้อมูล"]
keywords_en: ["ontology design", "entity resolution", "RDF triples", "property graph", "SPARQL", "Cypher query", "SHACL validation", "linked data"]
related: ["knowledge-base-builder", "vector-database", "data-mapping", "network-analysis"]
---
# knowledge-graph

## When to use
- Questions span relationships (who supplies what to whom, which part is in which assembly) that flat tables answer poorly.
- Several systems name the same entity differently and need linking under one identifier.
- You need a queryable model with a source recorded for every fact.

## When NOT to use
- Plain document search by meaning: use `semantic-search`.
- Only moving data between schemas without a graph model: use `data-mapping`.

## Procedure
1. List competency questions the graph must answer, such as which suppliers share a risky sub-supplier. They drive the schema.
2. Choose the model: RDF with OWL/RDFS (queried by SPARQL) when you need standards and inference, or a property graph (queried by Cypher or similar) for traversal-heavy applications. Confirm the target store.
3. Define entity types, relation types with direction and cardinality, and attributes. Reuse existing vocabularies (schema.org, SKOS, Dublin Core) before inventing terms.
4. Mint stable identifiers (URIs or surrogate IDs) that never encode changeable attributes.
5. Extract and map source data to triples or nodes and edges, and keep provenance on each fact: source, extraction date, confidence.
6. Run entity resolution: blocking, then string and attribute similarity, then a reviewed threshold. Log merges so they can be undone.
7. Validate constraints with SHACL or equivalent checks: required properties, domain and range, no orphan nodes.
8. Run every competency question as a query and compare results with a known-answer sample.

## Output
Ontology/schema file, loaded graph or load scripts, entity-resolution log, constraint report, and the tested query set.

## Verify
- Each competency question returns the expected answer on the known sample.
- Zero constraint violations, and every fact has a provenance record.
- A random sample of merged entities was checked by hand and shows no false merges.
