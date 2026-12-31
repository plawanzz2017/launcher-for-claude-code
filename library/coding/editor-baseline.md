---
name: editor-baseline
group: code-skill
description: "The controls every screen that lets a person edit something must ship with, without being asked: one item per view, a visible Edit entry, Save with an unsaved marker, Reset, step-by-step Undo and Redo, restore-original and a leave guard. Use when building or changing any editor, form, canvas, settings page or catalog with editable items."
keywords_th: ["ปุ่มแก้ไข", "ปุ่มบันทึก", "ย้อนกลับ", "รีเซ็ต", "หน้าแก้ไข", "แสดงทีละรายการ"]
keywords_en: ["undo", "redo", "save", "reset", "unsaved changes", "editor", "master-detail"]
related: ["ui-design", "web-accessibility", "usability-testing"]
defers_to: ["engineering-core", "tdd"]
---
# editor-baseline

## When to use
- Building or changing a screen where a person edits data, a design, a flow, a form or settings.
- Building a page that lists many items a person will open one at a time.

## When NOT to use
- Read-only reports with nothing to edit: only the one-item-per-view rule applies.
- A single field that saves immediately and can be changed back by typing again.

## Procedure
Ship all of this in the first version. Do not wait to be asked, and do not list it as optional.
1. **One item per view.** A list of many items opens one at a time. Clicking an item shows only that item, and its address can be shared. Never stack every item down one long page.
2. **Edit is visible.** Every item that can be edited has an Edit control on the item itself, and it opens that item directly.
3. **Save.** Save stays visible, is disabled when there is nothing to save, and validation errors appear next to it. Show the state in words: unsaved or saved.
4. **Undo and Redo, one step at a time.** Every change can be undone, including delete, move and connect. Ctrl+Z and Ctrl+Y work, except inside a text field, which keeps its own undo. A burst of typing in one field counts as one step.
5. **Reset.** Throw away all unsaved changes and go back to the last saved state. Reset itself can be undone.
6. **Restore original.** If an item ships with a default, offer to bring it back, because Reset cannot repair a mistake that was already saved. It takes effect only after Save.
7. **Leave guard.** Opening another item or closing the page with unsaved work asks first.
8. **Destructive actions** are undoable, or confirmed when they cannot be undone.
9. **Canvas at working size.** A diagram or canvas opens large enough to read and edit, filling the view. Never shrink it to fit the frame; what runs past the edge is reached with a visible scroll bar, the wheel and dragging.

## Output
- An editing screen with all the controls above, each with a clear label and a keyboard-reachable control.
- A note in the report for any control left out, with the reason.

## Verify
- Make a change, undo it, redo it, and confirm the unsaved marker follows the real state.
- Delete something and bring it back with Undo.
- Change something, press Reset, then undo the Reset.
- Save a bad change, restore the original, and confirm nothing is stored until Save.
- Try to leave with unsaved work and confirm the guard appears.
- Keep undo logic in pure functions with unit tests.
