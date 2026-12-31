---
name: rag-builder
group: ai-ml-agent-engineering
description: "Build a retrieval-augmented generation system end to end: ingest, chunk, index, hybrid retrieve, rerank, cite and evaluate. Pick it when an LLM must answer from your own documents."
keywords_th: ["สร้างระบบ RAG", "ถามตอบจากเอกสาร", "แชตบอทเอกสารองค์กร", "ตัดแบ่งข้อความ chunk", "ค้นหาแล้วตอบ", "อ้างอิงแหล่งที่มา", "ฐานความรู้ AI"]
keywords_en: ["retrieval augmented generation", "document chunking", "hybrid search", "reranker", "grounded answer citations", "RAG pipeline", "recall@k"]
related: ["embedding-pipeline", "vector-database", "knowledge-retrieval", "semantic-search"]
---
# rag-builder

## When to use
- A chatbot must answer from internal PDFs, wikis or SQL-exported text with citations.
- An existing RAG gives wrong or ungrounded answers and you must rebuild chunking, retrieval and prompt together.
- You need per-user access control so retrieval never returns documents the asker may not see.

## When NOT to use
- Only tuning retrieval quality on an existing index: use `knowledge-retrieval`.
- Only choosing or operating the vector store: use `vector-database`.

## Procedure
1. Inventory the corpus: formats, languages (Thai has no word spaces, so confirm a Thai word segmenter for lexical search), update frequency, owners and ACLs.
2. Parse with structure kept (headings, tables); chunk by section with a size target (for example 200-500 tokens, 10-20% overlap) and store source, page, section and ACL in metadata.
3. Embed via the pipeline and index dense vectors plus a BM25 index.
4. Retrieve hybrid: fuse rankings with reciprocal rank fusion, score = sum of 1/(k + rank), commonly k = 60; apply ACL and metadata filters inside the query, not after.
5. Rerank the top 20-50 with a cross-encoder and pass the top few chunks to the generator.
6. Prompt the generator to answer only from the chunks, cite chunk IDs, and abstain when evidence is missing.
7. Build a labeled question set and measure recall@k, MRR, answer faithfulness and abstention accuracy.
8. Monitor stale documents, empty-retrieval rate and latency p95.

## Output
A working pipeline spec or code with config (chunk size, k, fusion, reranker), the labeled eval set, and a metrics table with failure examples.

## Verify
- Gold passages appear in the top k for the labeled queries (report recall@k).
- A user without access to a document never gets its text back, tested with a canary document.
- Questions with no answer in the corpus produce an abstention, not an invented answer.
