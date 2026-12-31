---
name: knowledge-retrieval
group: ai-ml-agent-engineering
description: "Improve and measure the retrieval layer: query rewriting, hybrid ranking, reranking, filters and failure analysis. Pick it when relevant documents are not being found."
keywords_th: ["ค้นหาความรู้", "ปรับปรุงการค้นคืน", "ค้นไม่เจอเอกสาร", "เขียนคำค้นใหม่", "จัดอันดับผลลัพธ์", "วัดความแม่นยำการค้นหา", "rerank"]
keywords_en: ["retrieval quality", "query rewriting", "nDCG MRR", "reranking", "hybrid BM25 dense", "retrieval failure analysis", "multi-hop retrieval"]
related: ["rag-builder", "semantic-search", "knowledge-graph", "source-grounding"]
---
# knowledge-retrieval

## When to use
- Users report that an answer exists in the knowledge base but search does not surface it.
- You must compare BM25, dense and hybrid retrieval on real queries before choosing one.
- Multi-hop or ambiguous questions need query decomposition or rewriting.

## When NOT to use
- Building the whole ingestion-to-answer system from scratch: use `rag-builder`.
- Grading the final generated answer for hallucination: use `hallucination-checking`.

## Procedure
1. Collect real queries from logs (anonymized) and label relevant documents for each; a few hundred queries gives a usable spread.
2. Fix the metrics: recall@k, MRR and nDCG@10, plus latency p95.
3. Run baselines separately: BM25 (with a Thai word segmenter if the text is Thai), dense, and hybrid with reciprocal rank fusion.
4. Add query transformations one at a time (rewrite, expansion, decomposition) and keep each only if the metric gain exceeds run-to-run noise.
5. Add a cross-encoder reranker over the top 20-50 and check the latency cost.
6. Apply metadata filters (date, product, ACL) and test they do not drop gold documents.
7. Classify every miss: vocabulary mismatch, chunk boundary split, stale or missing document, filter error, or ACL block; fix the most frequent class first.

## Output
A retrieval report: metric table by method, chosen configuration, failure taxonomy with counts and examples, and a prioritized fix list.

## Verify
- Metrics are computed on queries not used while tuning.
- A paired comparison or bootstrap interval shows the chosen method beats the baseline beyond noise.
- Spot-checking ten random misses confirms the failure labels are correct.
