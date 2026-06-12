# Architecture

QuizMS is a layered application: two thin user interfaces (CLI and web) share one validated domain core over an engine-agnostic database layer.

```
┌────────────────────┐   ┌─────────────────────────────┐
│   CLI (quizms.cli) │   │  Web dashboard (quizms.web)  │
│   menu-driven REPL │   │  Flask app factory + views   │
└─────────┬──────────┘   └──────────────┬──────────────┘
          │                             │
          ▼                             ▼
┌──────────────────────────────────────────────────────┐
│        Repositories (quizms.repositories)            │
│  QuestionRepository · ParticipantRepository ·        │
│  ScoreRepository — validation + CRUD                 │
├──────────────────────────────────────────────────────┤
│             Models (quizms.models)                   │
│   Question · Participant · Score (frozen dataclasses)│
├──────────────────────────────────────────────────────┤
│             Database (quizms.db)                     │
│   connection mgmt · paramstyle adaptation · schema   │
├──────────────────────────────────────────────────────┤
│             Config (quizms.config)                   │
│   environment / .env driven settings                 │
└──────────────┬──────────────────────┬────────────────┘
               ▼                      ▼
           SQLite (default)       MySQL (optional)
```

## Layers

### `quizms.config` — configuration
A frozen `Config` dataclass built from environment variables (optionally loaded from `.env` via python-dotenv). Nothing else in the codebase reads `os.environ`, so all knobs are discoverable in one place.

### `quizms.db` — database access
`Database` owns connections, transactions (commit/rollback via a context manager), schema creation (`init_schema`, idempotent `CREATE TABLE IF NOT EXISTS`), and paramstyle adaptation: all SQL is written once with `?` placeholders and translated to `%s` for MySQL. **Every statement is parameterized** — the public API takes SQL and a parameter tuple separately.

### `quizms.models` — domain models
Frozen dataclasses with small derived helpers (`Question.options`, `Score.accuracy`). They carry no persistence logic; `from_row` converts database tuples.

### `quizms.repositories` — domain logic
One repository per entity. Each public method validates its inputs (`ValidationError` with a user-facing message, `DuplicateKeyError` for primary-key conflicts) before touching the database. Both UIs catch the same exception type, which keeps error handling uniform.

### `quizms.cli` — console interface
A menu-driven REPL preserving the original project's workflow. Pure presentation: reads input, calls repositories, prints results.

### `quizms.web` — web dashboard
- **App factory** (`create_app`) wires config, database, repositories (stored on `app.extensions`), CSRF protection, security headers, and error pages — and makes the app fully testable.
- **Views** (`views.py`): a single blueprint with server-rendered Jinja2 templates. POST-redirect-GET everywhere; validation errors re-render the form with HTTP 400 and the user's input preserved.
- **Frontend**: no frameworks. One CSS file implements the design system with custom properties for light/dark themes; one small JS file handles the theme toggle, mobile nav, flash dismissal, confirm dialogs, and button loading states. The Content-Security-Policy allows only same-origin assets, so there are no inline scripts/styles.

## Key decisions

| Decision | Rationale |
|----------|-----------|
| SQLite as default engine | Zero-setup out-of-the-box experience; MySQL stays available for the original database |
| Hand-rolled engine adapter instead of an ORM | The schema is 3 tables; SQLAlchemy would multiply the dependency footprint without paying for itself |
| Repositories raise, UIs render | One validation implementation serves both interfaces |
| Session-token CSRF instead of Flask-WTF | The forms are simple; one `before_request` hook covers every POST |
| Server-rendered HTML, no SPA | Simpler deployment, better SEO, accessible by default |

## Data model

```
questions(question_no PK, description, option_a..option_d, answer)
participants(reg_no PK, name, age_group, city, appearances)
scores(reg_no PK, participant_name, score, total_correct, total_wrong, total_attempted)
```

The tables intentionally mirror the original project (scores keeps its own
`participant_name` rather than a foreign key) to stay drop-in compatible with
existing data; see the migration note in the CHANGELOG.
