# Folder Structure

```
quiz-management-system/
├── .github/
│   ├── ISSUE_TEMPLATE/          # Bug report & feature request forms
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
│       └── ci.yml               # Lint, tests (3.10–3.13), build, deploy check
├── docs/
│   ├── ARCHITECTURE.md          # Layered design & key decisions
│   ├── API.md                   # Web route reference
│   ├── DEPLOYMENT.md            # Production deployment guide
│   ├── DEVELOPMENT.md           # Contributor setup guide
│   ├── FOLDER_STRUCTURE.md      # This file
│   ├── reports/                 # Original school project report & slides
│   └── screenshots/             # README screenshots
├── legacy/                      # Original scripts, preserved unchanged
│   ├── quiz_console.py          # The original nmew.py
│   ├── quiz_console_draft.py    # An earlier draft of the same script
│   ├── create_participants_table.py
│   └── README.md
├── src/
│   └── quizms/                  # The application package
│       ├── __init__.py          # Version metadata
│       ├── config.py            # Environment-driven configuration
│       ├── db.py                # Engine-agnostic database layer
│       ├── models.py            # Question / Participant / Score dataclasses
│       ├── repositories.py      # Validated CRUD per entity
│       ├── seed.py              # Idempotent demo dataset
│       ├── cli.py               # Console interface (python -m quizms.cli)
│       └── web/                 # Flask dashboard (python -m quizms.web)
│           ├── __init__.py      # create_app factory, CSRF, security headers
│           ├── __main__.py      # Dev server entry point
│           ├── views.py         # All routes (single blueprint)
│           ├── templates/       # Jinja2 templates
│           │   ├── base.html    # Layout: nav, theme toggle, footer
│           │   ├── dashboard.html
│           │   ├── questions/   # list.html, form.html
│           │   ├── participants/
│           │   ├── scores/
│           │   ├── quiz/        # take.html, result.html
│           │   └── errors/      # 403, 404, 500 pages
│           └── static/
│               ├── css/style.css       # Design system (light + dark)
│               ├── js/theme-init.js    # Pre-paint theme application
│               ├── js/app.js           # All interactions
│               └── favicon.svg
├── tests/
│   ├── conftest.py              # Isolated-database fixtures, CSRF helper
│   ├── test_repositories.py     # Unit tests for the domain layer
│   └── test_web.py              # Integration tests for the dashboard
├── .env.example                 # Documented configuration template
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE                      # MIT
├── README.md
├── SECURITY.md
├── pyproject.toml               # Packaging, deps, ruff & pytest config
└── requirements.txt             # Convenience runtime requirements
```

## Conventions

- **`src/` layout**: the package can't be imported accidentally from the repo root, so tests always exercise the installed package.
- **Templates mirror routes**: each entity has a folder with `list.html` and `form.html`; add/edit share the form template.
- **Data files live in `data/`** (created at runtime, git-ignored).
