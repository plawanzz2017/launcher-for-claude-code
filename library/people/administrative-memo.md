---
name: administrative-memo
group: hr-legal-administration
description: "Drafts an internal administrative memo or circular with correct header, purpose, effective date, action required and approval line. Use for notices on rules, schedules or office procedures."
keywords_th: ["บันทึกข้อความ", "หนังสือเวียน", "ประกาศภายใน", "เขียนบันทึกภายใน", "แจ้งระเบียบใหม่", "บันทึกเสนอผู้บริหาร"]
keywords_en: ["internal memo", "circular notice", "office announcement", "memorandum draft", "policy notice", "approval memo"]
related: ["memo-generator", "internal-announcement", "professional-email", "document-formatting"]
---
# administrative-memo

## When to use
- HR must notify staff of a changed working-hours or leave procedure with an effective date.
- An administrator needs a memo asking a director to approve a purchase, a room booking policy or an event.
- A circular must reach several departments with specific actions and deadlines.

## When NOT to use
- Tone-only rewriting of an existing email: use `professional-email`.
- Company-wide announcements with a communications angle: use `internal-announcement`.

## Procedure
1. Capture header fields: memo number if the organisation uses one, date, from, to, cc, subject. Ask for any missing recipient or approver.
2. State the purpose in one sentence, then the background with references to prior memos, policies or meeting decisions by their identifiers.
3. Write the decision or request as a numbered list: what, who, by when, effective date.
4. Separate facts from opinions; do not add commitments, amounts or dates the user did not supply.
5. Check confidentiality: exclude personal data not needed by all recipients and mark restricted distribution if required.
6. Add attachments list, contact person and approval or signature block.
7. Match the language and format the organisation uses (Thai official style or English); keep it to one page where possible.

## Output
A ready-to-edit memo: header, subject, purpose, background, action items table (action, owner, deadline), attachments, signature block. Provide it in Markdown, or hand off to the Word skill for a .docx.

## Verify
- Every date, name and amount appears in the user input or is marked as a placeholder.
- Each action item has exactly one owner and a deadline.
- The subject line matches the content and the effective date is not earlier than the memo date unless intended.

## Limits
The memo is an administrative draft; the issuing authority must approve it. Content that creates legal obligations for staff should be reviewed by HR or legal.
