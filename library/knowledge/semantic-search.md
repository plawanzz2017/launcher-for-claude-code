---
name: semantic-search
group: research-knowledge-management
description: "Design and evaluate embedding-based search: model choice, chunking, ANN index, hybrid BM25+vector fusion, and recall/nDCG measurement. Pick it when keyword search misses meaning or Thai paraphrases."
keywords_th: ["ค้นหาเชิงความหมาย", "เวกเตอร์เอมเบดดิ้ง", "ค้นหาแบบไฮบริด", "วัดคุณภาพการค้นหา", "จัดอันดับผลลัพธ์", "ค้นหาภาษาไทย", "ความคล้ายเชิงความหมาย"]
keywords_en: ["embedding search", "hybrid retrieval", "reciprocal rank fusion", "recall at k", "nDCG", "HNSW index", "reranking", "cosine similarity"]
related: ["vector-database", "embedding-pipeline", "rag-builder", "document-indexing"]
---
# semantic-search

## When to use
- Users phrase queries differently from the document wording, so keyword search returns nothing useful.
- You must pick between pure vector, pure BM25, and a hybrid for a Thai/English corpus.
- A search change needs proof that it improved results rather than a gut feeling.

## When NOT to use
- Designing the keyword index, analyzers, and ACLs: use `document-indexing`.
- Operating the vector store itself: use `vector-database`.

## Procedure
1. Define the use case, languages, corpus size, and latency and cost budgets.
2. Build an evaluation set first: 50-200 real queries with labeled relevant documents, including Thai, English, and mixed-language queries. Split it so tuning does not use the final test queries.
3. Choose the embedding model with Thai and multilingual support, and confirm maximum input length, dimensions, and license from its model card.
4. Chunk by structure with a size within the model's limit, keeping title and section prefix in each chunk for context.
5. Index vectors with an approximate nearest-neighbor method such as HNSW, and record parameters (M, efConstruction, efSearch). Normalize vectors if using cosine similarity.
6. Compare BM25 alone, vectors alone, and a hybrid using reciprocal rank fusion, score = sum of 1/(k + rank) with a starting k of 60, optionally followed by a cross-encoder reranker.
7. Measure recall@k, MRR, and nDCG@10, plus p95 latency, and compare to the baseline on the held-out queries.
8. Review failures by hand and sort them into chunking, model, or label problems.

## Output
Evaluation report with metrics table per configuration, the chosen configuration and parameters, and a failure analysis.

## Verify
- Metrics come from queries not used for tuning, and the baseline is included.
- Thai queries are reported separately from English ones.
- The index was rebuilt from scratch with the same settings and gave comparable results.
