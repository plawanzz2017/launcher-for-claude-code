---
name: worklog
description: The per-project checklist workbook (<Project>_Project_Checklist.xlsx) and its CLI. Use to read or change task state, add tasks, or park a question for the user.
---
# worklog
`{{PY}} "{{HOME}}\tools\worklog.py" <cmd>`, run in the project folder (or `--dir <folder>`).
- `init` creates the workbook; `status [--json]` lists open work (`actionable_ids` = can be done now).
- `add --step "2 Build" --task "..." [--dod "..."] [--est 3]`, `start <ID>`, `done <ID> -n "note"`, `block <ID> -n "reason"`.
- `ask "<question>" --assumed "<choice + reason>"` parks a question, `questions` lists them, `answered <ID>` closes one.
Never edit the workbook by hand from a script: always the CLI. When Excel holds the file open, rows are queued and written later.
