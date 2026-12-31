---
name: source-verification
group: research-knowledge-management
description: "Assesses whether a source is authentic, original and reliable: provenance, authorship, date, retraction and archive checks, with a graded register. Pick it before relying on a document, site or citation."
keywords_th: ["ตรวจสอบแหล่งที่มา", "ความน่าเชื่อถือของแหล่งข้อมูล", "ตรวจเอกสารอ้างอิง", "แหล่งข้อมูลปลอม", "ตรวจต้นทางข้อมูล", "ประเมินแหล่งข้อมูล", "ตรวจสอบเว็บไซต์"]
keywords_en: ["source credibility", "provenance check", "lateral reading", "citation validity", "retraction check", "Wayback archive", "primary versus secondary source", "source reliability rating"]
related: ["fact-checking", "web-research", "hallucination-checking", "source-grounding"]
---
# source-verification

## When to use
- A report cites sources that must be confirmed to exist and say what is claimed.
- A website, PDF or screenshot of unclear origin needs a reliability judgment.
- AI-generated text contains references that may be fabricated.

## When NOT to use
- Deciding whether a specific statement is true belongs to `fact-checking`.
- Checking model output against supplied documents belongs to `hallucination-checking`.

## Procedure
1. List every source with its claimed author, publisher, date and the claim it supports.
2. Establish provenance: who published it, their mandate and funding, and whether it is the original or a re-publication; trace to the primary source.
3. Use lateral reading: search what independent, reputable sources say about the publisher and author.
4. For papers, resolve the DOI (for example via Crossref), match title, authors and year, and check for retraction or correction notices.
5. For web pages, check domain registration details and archived snapshots (such as the Internet Archive) to detect edits or deleted content.
6. For files and images, inspect metadata and run a reverse image search; note that metadata can be altered.
7. Grade each source on authority, accuracy, currency, objectivity and independence, with a short reason.
8. Open the cited page or paragraph and confirm the quote or number appears there.

## Output
A source register table: source, type, provenance finding, checks run, grade, issues, and a use/do-not-use recommendation.

## Verify
- Every cited reference was opened and the specific claim located in it.
- Dates and authors in the register match the source itself, not a search snippet.
- Fabricated or unresolvable references are listed explicitly rather than dropped.
