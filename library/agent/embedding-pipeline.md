---
name: embedding-pipeline
group: ai-ml-agent-engineering
description: "Build and maintain the pipeline that turns text into embedding vectors: clean, chunk, batch, version and refresh. Pick it for model choice, re-embedding or drift problems."
keywords_th: ["สร้าง embedding", "แปลงข้อความเป็นเวกเตอร์", "เลือกโมเดล embedding", "embedding ภาษาไทย", "อัปเดตเวกเตอร์", "ประมวลผลเป็นชุด batch", "เวกเตอร์เพี้ยน"]
keywords_en: ["text embeddings", "batch embedding job", "re-embedding", "embedding model selection", "vector normalization", "embedding drift", "multilingual embeddings"]
related: ["vector-database", "rag-builder", "semantic-search", "data-cleansing"]
---
# embedding-pipeline

## When to use
- You must embed a corpus of Thai and English documents and need to pick a model with an evidence-based comparison.
- A model upgrade requires re-embedding millions of chunks without downtime.
- Search quality dropped after new data arrived and you suspect mixed model versions or drift.

## When NOT to use
- Configuring index type, HNSW parameters or storage: use `vector-database`.
- Designing the full question-answering flow: use `rag-builder`.

## Procedure
1. Clean input: strip markup, normalize Unicode (NFC for Thai), drop empty or duplicate text by content hash.
2. Chunk to fit the model's maximum input tokens; confirm the limit and the output dimension from the model's documentation.
3. Shortlist models and compare them on your own labeled query-passage pairs (recall@k, nDCG@10), including Thai queries; do not rely on public leaderboards alone.
4. Embed in batches with retry and backoff, and make each write idempotent using the content hash as the key.
5. L2-normalize if you will use cosine or inner product, and match the metric the model was trained for.
6. Store model name, version, dimension, chunk hash and timestamp with every vector; never mix model versions in one index.
7. Refresh incrementally on hash change; for a model switch, build a new index in parallel and cut over after the eval passes.
8. Track throughput, cost per million tokens, failure rate and a drift probe (similarity on a fixed golden set).

## Output
A pipeline definition with preprocessing rules, chosen model with comparison table, metadata schema, refresh and cutover plan, and a cost and throughput estimate.

## Verify
- Vector count equals chunk count and every dimension matches the index.
- Identical text gives cosine near 1, and golden pairs keep their expected similarity ordering after each run.
- Metadata shows exactly one model version in the live index.
