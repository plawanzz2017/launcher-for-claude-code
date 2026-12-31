---
name: source-grounding
group: ai-governance-enterprise-security
description: "Design and test controls forcing AI answers to cite retrievable, authorized sources with claim-to-passage traceability. Pick it when answers must be auditable back to documents."
keywords_th: ["อ้างอิงแหล่งที่มา", "ตอบจากเอกสารเท่านั้น", "ติดตามย้อนกลับคำตอบ AI", "citation AI", "ตอบตามฐานความรู้", "สิทธิ์เข้าถึงเอกสาร", "RAG ตรวจสอบได้"]
keywords_en: ["citation enforcement", "claim-to-passage mapping", "grounded generation", "retrieval permissions", "attribution check", "answer provenance", "abstain when unsupported"]
related: ["hallucination-checking", "source-verification", "rag-builder", "knowledge-retrieval"]
---
# source-grounding

## When to use
- An enterprise assistant must answer only from approved policy or contract documents and show where each statement came from.
- Auditors ask how a specific AI answer can be traced to a document version.
- Retrieval returns documents a user should not be able to see.

## When NOT to use
- Measuring how often a model invents facts: use `hallucination-checking`.
- Building the retrieval index itself: use `rag-builder`.

## Procedure
1. List approved sources with owner, version, classification and refresh cadence. Anything outside the list is out of scope.
2. Define the grounding rule: each factual sentence needs at least one citation to a passage ID plus document version; otherwise the system must abstain.
3. Enforce access control at retrieval time using the caller's identity, not after generation. Test with a user who lacks rights to a document.
4. Require structured output: answer claims, passage IDs, quoted spans. Reject output whose quoted span is not a substring of the stored passage.
5. Check entailment of each claim against its cited passage (NLI model or judge). Compute citation precision (cited passages that support the claim) and citation recall (supported claims that carry a citation).
6. Test adversarial cases: stale document versions, conflicting sources, injected instructions inside documents, questions with no source.
7. Log query, retrieved IDs, versions, answer and user to an append-only audit store.

## Output
Grounding control specification, test-suite results with citation precision and recall, access-control test evidence, and a sample audit-trail extract.

## Verify
- Every cited span exists verbatim in the stored passage version.
- A user without rights never receives content or citations from restricted documents.
- Questions with no source produce an abstention, not a plausible answer.
