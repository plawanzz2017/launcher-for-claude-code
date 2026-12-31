---
name: patent-research
group: research-knowledge-management
description: "Search patents and patent literature using CPC/IPC classes, families, and legal status for prior art or landscape work. Pick it for patent searches; it does not give legal opinions."
keywords_th: ["ค้นสิทธิบัตร", "งานที่มีอยู่ก่อน", "สิทธิบัตรคู่แข่ง", "จำแนกสิทธิบัตร", "คำขอสิทธิบัตร", "ภูมิทัศน์สิทธิบัตร", "สถานะสิทธิบัตร"]
keywords_en: ["prior art search", "CPC classification", "patent family", "freedom to operate", "claim chart", "patent landscape", "legal status check", "Espacenet"]
related: ["legal-research", "competitive-intelligence", "academic-research", "web-research"]
---
# patent-research

## When to use
- Checking whether an invention idea has prior art before drafting a filing.
- Mapping which competitors patent in a technology area (landscape).
- Preparing a claim chart of a product against specific granted claims for a patent attorney.

## When NOT to use
- Reading or interpreting a contract or statute: use `legal-research`.
- General company monitoring not tied to patents: use `competitive-intelligence`.

## Procedure
1. Define the technical feature set, the purpose (novelty, landscape, or freedom-to-operate), jurisdictions, and the cut-off date. For novelty, prior art must predate the priority date.
2. Build the query in layers: keywords with synonyms and truncation, then CPC/IPC classes, then inventor and assignee names. Confirm class codes against the official CPC scheme.
3. Search several databases such as Espacenet, Google Patents, WIPO PATENTSCOPE, USPTO Patent Public Search, and the Thai DIP database. Include non-patent literature.
4. Group results by patent family (INPADOC or DOCDB family ID) to avoid counting duplicates, and note the earliest priority date.
5. Screen titles and abstracts, then read claims for the shortlist. Independent claims define scope; abstracts do not.
6. Check legal status per jurisdiction (pending, granted, lapsed, expired) on the national register, since database status can lag.
7. Map claim elements to the product or idea in a claim chart, marking each element as met, not met, or unclear.

## Output
A search report: query log, family-level result table with legal status, shortlist with claim charts, and gaps. State that it is research and not a legal opinion.

## Verify
- Queries and dates are logged so another person can reproduce the search.
- Legal status was confirmed on the official register, not just a third-party aggregator.
- Relevance judgments rest on claims text, not on titles or abstracts.
