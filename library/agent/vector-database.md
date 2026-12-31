---
name: vector-database
group: ai-ml-agent-engineering
description: "Select, size, configure and operate a vector store: index type, distance metric, filtering, memory and recall tuning. Pick it when vector search is slow, inaccurate or needs capacity planning."
keywords_th: ["ฐานข้อมูลเวกเตอร์", "ตั้งค่า index เวกเตอร์", "ค้นหาความคล้าย", "pgvector", "ปรับ recall", "ประมาณหน่วยความจำ", "กรองตามเมทาดาทา"]
keywords_en: ["vector index", "HNSW parameters", "approximate nearest neighbor", "pgvector Qdrant Milvus", "recall vs latency", "metadata filtering", "vector quantization"]
related: ["embedding-pipeline", "rag-builder", "knowledge-retrieval", "postgresql-specialist"]
defers_to: ["ports"]
---
# vector-database

## When to use
- Choosing between a Postgres extension and a dedicated vector engine for a given corpus size and filter pattern.
- Queries are too slow or return poor neighbors and index parameters need tuning.
- Capacity planning for tens of millions of vectors, including memory and backup.

## When NOT to use
- Producing the vectors or choosing the embedding model: use `embedding-pipeline`.
- Designing relational schemas unrelated to vectors: use `database-design`.

## Procedure
1. Record the vector count, dimension, growth rate, filter columns, query rate and latency target.
2. Set the distance metric to the one the embedding model expects (cosine, inner product or L2) and keep it consistent between index and query.
3. Estimate memory: raw size = N x dim x 4 bytes for float32, then add index overhead; confirm the overhead for the chosen engine. Consider scalar or product quantization if it does not fit.
4. Pick the index: HNSW (tune M, ef_construction, ef_search) or IVF (nlist, nprobe); confirm which the engine supports.
5. Measure recall@10 against exact brute-force search on a sample of real queries, then sweep ef_search or nprobe to plot recall vs p95 latency.
6. Test filtered queries, since filtering can reduce recall in graph indexes; add partitioning or payload indexes where needed.
7. Enforce tenant isolation in every query and plan backup, restore and rebuild time.
8. If the engine is a network service, claim its port through the registry rather than using a default.

## Output
An engine decision note, index configuration, sizing table, recall-latency curve and an operations runbook (backup, rebuild, monitoring).

## Verify
- Recall@10 versus exact search meets the target at the chosen setting.
- Measured memory is within the estimate plus overhead, with a restore test completed.
- A cross-tenant query with filters returns zero foreign records.
