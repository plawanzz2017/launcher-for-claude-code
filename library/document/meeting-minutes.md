---
name: meeting-minutes
group: document-office-automation
description: "Turns notes or transcripts into formal minutes with attendees, decisions, numbered action items, owners and due dates. Use right after a meeting."
keywords_th: ["รายงานการประชุม", "สรุปการประชุม", "บันทึกประชุม", "มติที่ประชุม", "action item", "ติดตามงานหลังประชุม"]
keywords_en: ["meeting notes", "minutes of meeting", "MoM", "decisions log", "action items", "transcript summary"]
related: ["action-item-extraction", "meeting-agenda", "decision-log", "meeting-coordination"]
---
# meeting-minutes

## When to use
- A raw transcript or messy notes from a board, project or committee meeting need formal minutes.
- A meeting produced decisions and tasks that must be circulated for approval.
- Minutes must follow an existing organization template and numbering.

## When NOT to use
- Only extracting a task list with no minutes document: use `action-item-extraction`.
- Preparing the agenda before the meeting: use `meeting-agenda`.

## Procedure
1. Collect the header facts: meeting title, date, start and end time, venue or link, chair, secretary, attendees, apologies. Check quorum if the charter requires it.
2. If dates use the Buddhist Era, confirm the conversion (BE = CE + 543) and keep one era throughout.
3. Map the notes to the agenda items in order; add any extra topics under any other business.
4. For each item record discussion in two to four lines, then a separate Decision line with ID (D-01, D-02) and who proposed or approved if stated.
5. Extract action items into a table: ID, task, owner, due date, status. Flag any item lacking an owner or date instead of inventing one.
6. Review the previous meeting's open actions and mark closed, carried or overdue.
7. Add next meeting date and a signature or approval block.
8. Keep wording neutral; do not attribute statements the notes do not support.

## Output
A formatted minutes document with decision and action tables, plus a short list of ambiguities to confirm with attendees.

## Verify
- Every action has an owner and due date or is explicitly flagged.
- Names, dates and numbers match the source notes.
- Every agenda item appears in the minutes, and decisions are not mixed into discussion text.
