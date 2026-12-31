---
name: document-summarizer
group: document-office-automation
description: "Condenses reports, contracts or papers into faithful summaries with page references and verified figures. Use when readers need the gist without losing key numbers."
keywords_th: ["สรุปเอกสาร", "ย่อรายงาน", "สรุปสาระสำคัญ", "สรุปไฟล์ PDF", "สรุปบทความ", "ทำ executive summary"]
keywords_en: ["summarize report", "TL;DR", "executive summary", "key takeaways", "abstract", "condense document"]
related: ["presentation-summarizer", "executive-briefing", "collaboration-summary", "clinical-document-summary"]
---
# document-summarizer

## When to use
- A long report or contract needs a one-page summary for a manager.
- Several documents on one topic need a combined digest with sources.
- A summary must keep exact figures, dates and obligations traceable to pages.

## When NOT to use
- Summarizing slide decks: use `presentation-summarizer`.
- Medical records needing clinical safety care: use `clinical-document-summary`.

## Procedure
1. Confirm audience, desired length and format. For large files, ask the user which pages or sections to read before loading everything.
2. Scan structure first: title, headings, abstract, conclusion, tables. Note the page count.
3. Extract the main claims, decisions, figures, dates, parties and obligations, each with a page or section reference.
4. Set a compression target (for example 10 to 20 percent of source length) and allocate space by importance, not by source length.
5. Write the summary in the order: purpose, key findings, numbers, risks or caveats, recommended actions if the source gives them.
6. Separate what the source states from your inference, and label inference explicitly. Add no outside facts.
7. Re-check each number, unit and name against the source text.

## Output
A summary at the requested length, with page references per point, a table of key figures, and a list of sections not read or unclear.

## Verify
- Every figure and date in the summary matches the source exactly.
- No statement appears that the source does not support.
- Material caveats or negative findings from the source are not dropped.
