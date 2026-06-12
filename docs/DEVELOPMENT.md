# Development Setup Guide

## Prerequisites

- Python **3.10 or newer**
- Git

## Setup

```bash
git clone https://github.com/aashishbharti04/quiz-management-system.git
cd quiz-management-system

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -e ".[dev]"
```

`-e` installs the package in editable mode — changes under `src/quizms` take effect immediately.

## Day-to-day commands

| Task | Command |
|------|---------|
| Run the web dashboard | `python -m quizms.web` (http://127.0.0.1:5000) |
| Run the CLI | `python -m quizms.cli` |
| Run tests | `pytest` |
| Lint | `ruff check src tests` |
| Auto-format | `ruff format src tests` |
| Seed demo data | CLI option 8, or the "Load demo data" button on an empty dashboard |

## Configuration

Copy `.env.example` to `.env` for local overrides. Without one, the app uses SQLite at `data/quizms.db` and a random per-start secret key — fine for development.

## Project layout

See [FOLDER_STRUCTURE.md](FOLDER_STRUCTURE.md). Key rule: UIs (CLI/web) never run SQL — they go through repositories, which validate input and raise `ValidationError` for anything invalid.

## Testing notes

- Each test gets a fresh SQLite database in a temp directory (`conftest.py`).
- Web tests use Flask's test client; `csrf_client.post_form(...)` posts with a valid CSRF token.
- Add a test for every behavior change. The suite must stay green on Python 3.10–3.13 (CI enforces this).

## Style

- Ruff is the single source of truth (`pyproject.toml`: rules `E,F,W,I,UP,B,SIM`, line length 100).
- Typed signatures everywhere; frozen dataclasses for domain models.
- Comments only where the code can't speak for itself.
