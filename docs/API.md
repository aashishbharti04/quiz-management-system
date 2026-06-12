# Web Route Reference

QuizMS is a server-rendered application; these routes return HTML. All POST requests require a `_csrf_token` form field (rendered automatically into every form) and respond `403` without it.

## Dashboard

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Stats overview, top-5 leaderboard, latest questions |
| POST | `/seed` | Load the idempotent demo dataset, redirect to `/` |

## Questions

| Method | Path | Description |
|--------|------|-------------|
| GET | `/questions` | Question bank (cards) |
| GET / POST | `/questions/add` | Add-question form / create (400 + message on invalid input) |
| GET / POST | `/questions/<question_no>/edit` | Edit form / update |
| POST | `/questions/<question_no>/delete` | Delete question |

Form fields: `question_no` (add only), `description`, `option_a`–`option_d`, `answer` (one of `A`–`D`).

## Participants

| Method | Path | Description |
|--------|------|-------------|
| GET | `/participants` | Participant table |
| GET / POST | `/participants/add` | Registration form / create |
| GET / POST | `/participants/<reg_no>/edit` | Edit form / update |
| POST | `/participants/<reg_no>/delete` | Delete participant |

Form fields: `reg_no` (add only), `name`, `age_group`, `city`, `appearances`.

## Scores

| Method | Path | Description |
|--------|------|-------------|
| GET | `/scores` | Leaderboard, ranked by score descending |
| GET / POST | `/scores/add` | Record a score (recording an existing `reg_no` replaces the entry) |
| POST | `/scores/<reg_no>/delete` | Delete a score entry |

Form fields: `reg_no`, `participant_name`, `score`, `total_correct`, `total_wrong`, `total_attempted`. Validation rejects `correct + wrong > attempted`.

## Quiz player

| Method | Path | Description |
|--------|------|-------------|
| GET | `/quiz` | Render all questions as a quiz |
| POST | `/quiz` | Score submitted answers (`q<question_no>=A..D`), show result + review |

## Error pages

`403` (CSRF failure), `404`, and `500` render branded error templates.

## Status code conventions

- `200` — page rendered successfully (including quiz results)
- `302` — successful write, redirecting (POST-redirect-GET)
- `400` — validation failure; the form re-renders with the submitted values and an error flash
- `403` — missing/invalid CSRF token
