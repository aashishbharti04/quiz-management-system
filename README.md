<div align="center">

# 🎯 QuizMS — Quiz Software Management System

**An open-source quiz management platform with a modern web dashboard and a classic CLI.**

Manage questions, register participants, record scores, and run live quizzes — backed by SQLite (zero setup) or MySQL.

[![CI](https://github.com/aashishbharti04/quiz-management-system/actions/workflows/ci.yml/badge.svg)](https://github.com/aashishbharti04/quiz-management-system/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Code style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

---

## 📖 Project Overview

QuizMS started as a school project — a console script talking to MySQL — and has been transformed into a production-ready, open-source application while preserving every original feature. It now offers:

- A **web dashboard** (Flask) with light/dark mode, a leaderboard, and a built-in quiz player.
- A **command-line interface** that keeps the original menu-driven workflow.
- A **clean architecture**: typed models, validated repositories, and an engine-agnostic database layer with fully parameterized SQL.

The original scripts are preserved unchanged in [`legacy/`](legacy/) for reference.

## ✨ Features

| Area | Highlights |
|------|------------|
| 📝 Question bank | Add, edit, delete multiple-choice questions with four options and a marked answer |
| 🙋 Participants | Register participants with registration number, age group, city, and appearance count |
| 🏆 Scores & leaderboard | Record scores, automatic ranking, accuracy bars, average-score stat |
| 🎮 Quiz player | Take a quiz in the browser, instant scoring, per-question answer review |
| 🌗 Theming | Light & dark mode with OS preference detection and per-user persistence |
| 📱 Responsive | Phone, tablet, and desktop layouts; tables collapse into cards on small screens |
| ♿ Accessible | Semantic HTML, skip link, focus states, ARIA labels, reduced-motion support |
| 🔐 Secure | Parameterized SQL, CSRF tokens, security headers (CSP, nosniff, frame-deny), env-based secrets |
| 🗄️ Two database engines | SQLite by default (no setup), MySQL supported for the original `quiz_comp` database |
| 🌱 Demo data | One-click demo dataset to explore the dashboard instantly |

## 📸 Screenshots

| Dashboard (light) | Dashboard (dark) |
|---|---|
| ![Dashboard in light mode](docs/screenshots/dashboard-light.png) | ![Dashboard in dark mode](docs/screenshots/dashboard-dark.png) |

| Question bank | Leaderboard | Quiz player |
|---|---|---|
| ![Question bank](docs/screenshots/questions.png) | ![Leaderboard](docs/screenshots/leaderboard.png) | ![Quiz player](docs/screenshots/quiz.png) |

## 🚀 Installation Guide

**Prerequisites:** Python 3.10+ and `pip`. Git for cloning.

```bash
# 1. Clone the repository
git clone https://github.com/aashishbharti04/quiz-management-system.git
cd quiz-management-system

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3. Install
pip install -e .

# Optional extras:
pip install -e ".[mysql]"   # MySQL support
pip install -e ".[dev]"     # tests + linter
```

## 🖥️ Usage Guide

### Web dashboard

```bash
python -m quizms.web
# or, after install:
quizms-web
```

Open <http://127.0.0.1:5000>. On a fresh database, click **Load demo data** to explore with sample questions, participants, and scores.

### Command-line interface

```bash
python -m quizms.cli
# or:
quizms
```

The CLI keeps the original menu (add questions, register participants, record scores, display data) and adds listing, a leaderboard, deletion, and demo seeding.

### Running tests

```bash
pip install -e ".[dev]"
pytest
ruff check src tests
```

## ⚙️ Configuration Guide

Copy [`.env.example`](.env.example) to `.env` and adjust. Key settings:

| Variable | Default | Description |
|----------|---------|-------------|
| `QUIZMS_DB_ENGINE` | `sqlite` | `sqlite` or `mysql` |
| `QUIZMS_SQLITE_PATH` | `data/quizms.db` | SQLite file location |
| `QUIZMS_MYSQL_HOST/PORT/USER/PASSWORD/DATABASE` | — | MySQL connection (engine `mysql`) |
| `QUIZMS_SECRET_KEY` | random per start | Session/CSRF signing key — set a fixed value in production |
| `QUIZMS_HOST` / `QUIZMS_PORT` | `127.0.0.1` / `5000` | Dev server bind address |
| `QUIZMS_DEBUG` | `false` | Flask debug mode (never in production) |

**Migrating from the original project:** the question table was renamed `questions1` → `questions` and columns were given descriptive names. If you have existing MySQL data, see the migration note in [CHANGELOG.md](CHANGELOG.md).

## ☁️ Deployment Guide

Quick production start with [Waitress](https://docs.pylonsproject.org/projects/waitress/) (cross-platform WSGI server):

```bash
pip install -e ".[prod]"
waitress-serve --host 0.0.0.0 --port 8000 --call quizms.web:create_app
```

Set `QUIZMS_SECRET_KEY` and your database settings via environment variables. Full instructions (gunicorn, reverse proxy, HTTPS checklist) are in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## 🤝 Contributing Guide

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for the development setup, coding standards, and pull-request process. By participating you agree to our [Code of Conduct](CODE_OF_CONDUCT.md).

Found a security issue? Please follow [SECURITY.md](SECURITY.md) instead of opening a public issue.

## ❓ FAQ

**Do I need MySQL?**
No. SQLite is the default and needs zero setup. MySQL remains supported for compatibility with the original project (`pip install -e ".[mysql]"` and set `QUIZMS_DB_ENGINE=mysql`).

**Where is my data stored?**
With SQLite, in `data/quizms.db` (git-ignored). Delete the file to reset everything.

**Can I still use the old console scripts?**
They're preserved in [`legacy/`](legacy/), but the new CLI (`python -m quizms.cli`) does everything they did — safely.

**How do I reset the demo data?**
Demo seeding is idempotent; it never duplicates rows. To start fresh, delete the SQLite file and restart.

**Does the quiz player save scores automatically?**
It shows your result and a full answer review; saving to the leaderboard is a deliberate one-click action so practice runs don't pollute rankings.

## 📚 Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Folder structure](docs/FOLDER_STRUCTURE.md)
- [Route/API reference](docs/API.md)
- [Deployment](docs/DEPLOYMENT.md)
- [Development setup](docs/DEVELOPMENT.md)
- Original school project report: [`docs/reports/`](docs/reports/)

## 📄 License Information

Released under the [MIT License](LICENSE) — free to use, modify, and distribute.

---

<div align="center">

### 📬 Contact

**Aashish Bharti** · [aashish@marketdoctorsonline.com](mailto:aashish@marketdoctorsonline.com)

[LinkedIn](https://in.linkedin.com/in/aashana1012) · [GitHub](https://github.com/aashishbharti04) · [YouTube](https://www.youtube.com/@CodeWithAsur) · [Instagram](https://www.instagram.com/asurwave1012?igsh=ZDBlY2NtczJ5cmMw)

© QuizMS — Quiz Software Management System. All rights reserved.

*This project is open source and available for educational, learning, and community contributions.*

</div>
