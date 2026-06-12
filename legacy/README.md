# Legacy code (original project)

These files are the original school project, preserved **unchanged** for reference and history. They are not used by the application and are excluded from linting.

| File | What it was |
|------|-------------|
| `quiz_console.py` | The original `nmew.py` — console menu inserting questions/participants/scores into MySQL via string-concatenated SQL |
| `quiz_console_draft.py` | An earlier draft of the same script (contains known bugs, kept as-is) |
| `create_participants_table.py` | One-off script that created the `participants` table |

Everything these scripts did is now covered — safely — by the `quizms` package:

- `python -m quizms.cli` reproduces the original menu with input validation and parameterized SQL.
- `Database.init_schema()` replaces the commented-out `CREATE TABLE` statements.
- Credentials moved from source code to environment variables.

⚠️ Do not run these scripts against a real database: they are vulnerable to SQL injection and contain hardcoded credentials. That's precisely why they were replaced.
