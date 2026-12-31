---
name: python-developer
group: programming-software-engineering
description: "Writes and fixes Python code with typing, pytest tests, linting and safe dependency handling. Pick it for Python scripts, services, data tools or fixing Python bugs."
keywords_th: ["เขียนไพธอน", "แก้บั๊ก python", "สคริปต์ python", "เขียนเทสต์ pytest", "จัดการ virtualenv", "type hint", "ทำ API ด้วย FastAPI"]
keywords_en: ["pytest", "type hints mypy", "ruff lint", "virtual environment", "pyproject.toml", "FastAPI", "asyncio", "dataclasses"]
related: ["unit-testing", "code-refactoring", "backend-development", "dependency-management"]
defers_to: ["engineering-core", "tdd"]
---
# python-developer

## When to use
- A Python script, CLI or service must be written or extended.
- A Python traceback or wrong output needs a root-cause fix with a regression test.
- A Python project needs typing, linting or dependency cleanup.

## When NOT to use
- Broad failure investigation across systems: use `debugging`.
- Pure test design with no implementation: use `unit-testing`.

## Procedure
1. Identify the Python version, environment manager and config (`pyproject.toml`, `requirements*.txt`) by reading them; do not assume.
2. Reproduce the problem or define the target behavior as a failing pytest test first.
3. Read surrounding modules and follow existing conventions for naming, structure and error handling.
4. Implement with type hints, small functions, `pathlib` for paths, context managers for files and connections, and specific exceptions instead of bare `except`.
5. Avoid known traps: mutable default arguments, late-binding closures, naive datetimes, blocking calls inside `async` code, `shell=True` with user input, unpickling untrusted data, and string-built SQL (use parameters).
6. Run the tests, then the project's linter and type checker (for example `ruff` and `mypy`) if configured; use the repo's own commands.
7. For new dependencies, check necessity, pin versions in the project's format, and keep secrets in environment variables, never in code.
8. Keep the diff minimal and note any behavior change.

## Output
The code change as a diff, new or updated pytest tests, and the exact commands run with their results.

## Verify
- The new test fails before the change and passes after.
- The full existing suite and configured linters still pass.
- No hard-coded credentials, paths or ports appear in the diff.
