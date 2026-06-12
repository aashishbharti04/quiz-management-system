# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] — 2026-06-12

Complete transformation of the original console script into a production-ready open-source application. All original features are preserved.

### Added
- **Web dashboard** (Flask): stats overview, question bank with cards, participant table, ranked leaderboard with accuracy bars, and an in-browser quiz player with answer review.
- **Light & dark themes** with OS-preference detection and persistence.
- **New CLI** (`python -m quizms.cli`) keeping the original menu and adding listing, leaderboard, deletion, and demo seeding.
- **SQLite support** as the default database engine — zero setup; MySQL remains available via `QUIZMS_DB_ENGINE=mysql`.
- Input validation with friendly error messages on every write path.
- CSRF protection, security headers (CSP, `X-Frame-Options`, `nosniff`), and environment-based secrets (`.env.example`).
- Test suite (pytest, 28 tests) covering repositories, web routes, CSRF, and an SQL-injection regression test.
- CI workflow (lint, tests on Python 3.10–3.13, package build), issue/PR templates, and full project documentation under `docs/`.
- Packaging via `pyproject.toml` with console scripts `quizms` and `quizms-web`.

### Changed
- Refactored the single script into a layered package: `config` → `db` → `repositories` → CLI / web.
- All SQL is now parameterized (the original concatenated raw input into queries).
- Database credentials moved from source code to environment variables.
- Table `questions1` renamed to `questions` with descriptive column names.

### Migration from the original project
If you have existing data in the original MySQL `quiz_comp` database, run:

```sql
RENAME TABLE questions1 TO questions;
ALTER TABLE questions
  CHANGE qno_no  question_no INT PRIMARY KEY,
  CHANGE qno_desc description TEXT,
  CHANGE opt_a option_a TEXT, CHANGE opt_b option_b TEXT,
  CHANGE opt_c option_c TEXT, CHANGE opt_d option_d TEXT,
  CHANGE ans answer VARCHAR(1);
ALTER TABLE participants
  CHANGE pname name VARCHAR(100),
  CHANGE no_of_appearances_made appearances INT;
ALTER TABLE scores
  CHANGE scores score INT;
```

### Removed
- Duplicate copies of `nmew.py` (the originals are preserved once each in `legacy/`).

## [0.1.0] — original school project

- Console menu to insert questions, participants, and scores into MySQL, and display questions.
