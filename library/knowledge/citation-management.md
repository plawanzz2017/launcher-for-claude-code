---
name: citation-management
group: research-knowledge-management
description: "Clean, deduplicate, and format bibliographies (BibTeX/RIS to APA 7, Vancouver, etc.) and reconcile in-text citations with the reference list. Pick it for reference-list work."
keywords_th: ["จัดการอ้างอิง", "บรรณานุกรม", "รูปแบบ APA", "เอกสารอ้างอิง", "แปลงรูปแบบการอ้างอิง", "ตรวจสอบ DOI", "รายการอ้างอิงซ้ำ"]
keywords_en: ["bibliography", "BibTeX cleanup", "reference list", "APA 7", "Vancouver style", "DOI lookup", "CSL style", "deduplicate references"]
related: ["source-verification", "literature-review", "academic-research", "fact-checking"]
---
# citation-management

## When to use
- Converting a reference list between styles (for example APA 7 to Vancouver) for a manuscript resubmission.
- Cleaning a BibTeX/BibLaTeX or RIS export with duplicates, missing DOIs, and inconsistent keys.
- Checking that every in-text citation has a reference entry and every reference is cited.

## When NOT to use
- Judging whether a source's claim is true: use `fact-checking` or `source-verification`.
- Searching for and summarizing papers on a topic: use `literature-review`.

## Procedure
1. Confirm the target style (CSL style name or journal author guide, and its edition) and the source format (BibTeX, RIS, CSV, Word fields).
2. Normalize entries: correct entry type (article, book, chapter, preprint), author order, corporate authors in braces, en dash in page ranges, title casing per style. Keep Thai names as the source prints them.
3. Resolve identifiers by checking each DOI against Crossref or the publisher page. Flag entries with no DOI or URL; never invent one, mark it as to be confirmed.
4. Deduplicate by DOI first, then by normalized title + year + first author. Keep the most complete record and log merged keys.
5. Assign stable keys (authorYEARword) and keep an old-to-new key map so existing manuscript citations do not break.
6. Cross-check in-text vs. list: orphan citations, uncited references, and year-suffix disambiguation (2020a/2020b).
7. Check for retractions and preprints that now have a published version, using the publisher page or the Retraction Watch database.
8. Render the final list in the requested style.

## Output
A formatted bibliography file plus an exceptions table (key, issue, action taken, still open).

## Verify
- Spot-check at least 10% of entries against the DOI landing page for authors, year, and pages.
- The set of in-text citations equals the set of reference entries, with zero orphans.
- Style details (et al. threshold, ordering, punctuation) match the style's own published examples.
