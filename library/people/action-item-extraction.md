---
name: action-item-extraction
group: communication-collaboration
description: "Extract action items from meeting notes, chat or email threads, each with owner, due date and status, and flag the ambiguous ones. Use when raw text must become a trackable follow-up list."
keywords_th: ["ดึง action item", "สรุปงานที่ต้องทำ", "รายการติดตามงาน", "ใครทำอะไรเมื่อไหร่", "สกัดงานจากบันทึกประชุม", "to-do จากการประชุม", "ผู้รับผิดชอบและกำหนดส่ง"]
keywords_en: ["action items", "follow-up list", "owner and due date", "task extraction", "meeting takeaways", "next steps", "RACI"]
related: ["meeting-minutes", "follow-up-message", "decision-log", "data-extraction"]
defers_to: ["worklog"]
---
# action-item-extraction

## When to use
- A meeting transcript or minutes must be turned into a list of owned tasks.
- A long email or chat thread hides commitments that nobody has logged.
- A weekly review needs open items consolidated from several sources.

## When NOT to use
- Producing the full narrative record of a meeting: use `meeting-minutes`.
- Writing the reminder message to owners: use `follow-up-message`.

## Procedure
1. Read the source in full and note its date, participants and any stated date reference ("next Friday") so relative dates can be resolved.
2. Identify commitments by verbs and phrases: "will", "to do", "please send", "agreed to", "need to", plus Thai forms such as "จะทำ", "รับไปดำเนินการ", "ฝาก". Exclude opinions and background discussion.
3. For each item write a verb-first task, a single accountable owner (use RACI: one Accountable), and a due date converted to absolute form.
4. If owner or date is missing, do not guess: set the field to "TBD" and put the item in a separate clarification list with the question to ask.
5. Link each item to the source line or timestamp and to related decisions.
6. Merge duplicates across sources and keep the earliest date unless a later one was explicitly agreed.
7. Assign priority and status (open, blocked, done) and note dependencies on other items.
8. Sort by due date and group by owner.

## Output
A table of action items: ID, task, owner, due date (absolute), priority, status, source reference; followed by a list of unresolved owner/date questions.

## Verify
- Every item traces to a line in the source; nothing was invented.
- No item has two owners, and unknown owners or dates are marked TBD, not guessed.
- Relative dates were converted using the correct source date.
