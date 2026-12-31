---
name: fact-checking
group: research-knowledge-management
description: "Checks specific claims against evidence: decomposes statements, recomputes numbers, verifies quotes and context, and returns a verdict with sources. Pick it to confirm or debunk a statement."
keywords_th: ["ตรวจสอบข้อเท็จจริง", "เช็คข่าวจริงหรือปลอม", "ตรวจข้อมูลก่อนเผยแพร่", "ยืนยันตัวเลข", "ตรวจคำพูดอ้างอิง", "แฟคเช็ก", "ข่าวปลอม"]
keywords_en: ["claim verification", "verdict rating", "debunk", "quote verification", "statistic check", "misleading context", "pre-publication review", "misinformation"]
related: ["source-verification", "hallucination-checking", "evidence-grading", "web-research"]
---
# fact-checking

## When to use
- A draft article, deck or post contains statistics and statements that must be confirmed before publishing.
- A viral claim or quote needs a verdict with evidence.
- A manager asks whether a number in a report is correct.

## When NOT to use
- Rating the overall reliability of a publisher or document belongs to `source-verification`.
- Open-ended topic investigation belongs to `web-research`.

## Procedure
1. Extract each checkable claim as one atomic statement; separate facts from opinion and predictions.
2. Note exact wording, speaker, date, place and the context in which the claim was made.
3. Find the primary evidence: official statistics, filings, court or regulator documents, original recordings or full transcripts.
4. Recompute numbers: confirm units, base year, denominator, and calculate percent change = (new - old) / old; check that percent and percentage point are not confused.
5. Verify quotes against the full original, not an excerpt, and look for trimmed context.
6. Search for credible contrary evidence and earlier fact-checks, then compare.
7. Assign a verdict from a fixed scale (true, mostly true, misleading, unsupported, false) and explain the deciding evidence in two sentences.
8. Record what could not be verified and why.

## Output
A claim table: claim, verdict, evidence with links and dates, recomputed figures, context notes, confidence and unresolved items.

## Verify
- Each verdict cites at least one primary or two independent sources.
- Recalculated figures match the source data and the units agree.
- The checked wording is identical to the original claim, not a paraphrase that changes meaning.
