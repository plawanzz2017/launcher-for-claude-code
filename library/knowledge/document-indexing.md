---
name: document-indexing
group: research-knowledge-management
description: "Build a searchable index over documents: text extraction, chunking, metadata, analyzers (including Thai segmentation), incremental updates, and permissions. Pick it for keyword/BM25 index design."
keywords_th: ["ทำดัชนีเอกสาร", "ดัชนีค้นหา", "ตัดคำภาษาไทย", "เมทาดาทา", "อัปเดตดัชนี", "แบ่งเอกสารเป็นชิ้น", "ค้นหาเต็มข้อความ"]
keywords_en: ["full-text index", "inverted index", "BM25", "text analyzer", "Thai word segmentation", "chunking strategy", "incremental reindex", "search schema"]
related: ["semantic-search", "knowledge-retrieval", "ocr-document", "embedding-pipeline"]
---
# document-indexing

## When to use
- A shared drive of PDFs, Word files, and emails must become searchable by keyword and metadata.
- Search misses Thai text because the analyzer assumes spaces between words.
- An index is stale or leaks restricted documents and needs incremental updates and access filtering.

## When NOT to use
- Ranking by meaning with embeddings: use `semantic-search`.
- Reading text out of scanned images only: use `ocr-document`.

## Procedure
1. Inventory the corpus: file types, volume, languages, scan vs. born-digital, update frequency, and who may see what.
2. Extract text and structure (headings, tables, page numbers). Send scans through OCR and record the engine and a confidence score.
3. Define the schema: id, title, body, source path/URL, author, dates, document type, language, access-control list, content hash. Choose which fields are searchable, filterable, or stored only.
4. Configure analyzers per language: lowercase, Unicode normalization, stop words, stemming for English. For Thai use a dictionary-based word segmenter, since there are no spaces; confirm the segmenter's name and version.
5. Chunk long documents by section or around 200-500 tokens with some overlap, keeping the parent document id and page for citation.
6. Tune ranking: BM25 parameters (k1, b) and field boosts such as title above body, checked against a query set.
7. Index incrementally using content hashes and deletion tombstones, and schedule reindexing when the analyzer changes.
8. Apply ACL filters at query time, not only at display time.

## Output
Index schema and analyzer config, ingestion script, refresh schedule, and a short report of corpus coverage and extraction failures.

## Verify
- Document count in the index matches the source inventory, with failures listed.
- Thai test queries (including compound words) return known documents.
- A user without access cannot retrieve a restricted document through any query.
