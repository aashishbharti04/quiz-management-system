# Contributing to QuizMS

Thanks for your interest in contributing! This guide explains how to get set up and what we expect from contributions.

## Getting started

1. **Fork** the repository and clone your fork.
2. Create a virtual environment and install in editable mode with dev tools:

   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
   pip install -e ".[dev]"
   ```

3. Run the test suite to confirm everything is green:

   ```bash
   pytest
   ```

4. Start the dashboard with `python -m quizms.web` and the CLI with `python -m quizms.cli`.

More detail lives in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Making changes

- Create a feature branch: `git checkout -b feat/short-description`.
- Keep changes focused — one logical change per pull request.
- Add or update **tests** for any behavior change (`tests/`).
- Run the checks locally before pushing:

  ```bash
  ruff check src tests
  ruff format src tests
  pytest
  ```

- Follow the existing code style: typed functions, validated inputs, parameterized SQL only. Never build SQL by string concatenation.

## Commit messages

Use clear, imperative messages, e.g. `Add CSV export for the leaderboard`. Conventional Commit prefixes (`feat:`, `fix:`, `docs:`…) are appreciated but not required.

## Pull requests

1. Push your branch and open a PR against `main`.
2. Fill in the PR template — describe **what** changed and **why**.
3. Make sure CI passes (lint + tests on all supported Python versions).
4. A maintainer will review; please respond to feedback within the PR.

## Reporting bugs & requesting features

Use the [issue templates](https://github.com/aashishbharti04/quiz-management-system/issues/new/choose). For security vulnerabilities, follow [SECURITY.md](SECURITY.md) instead of opening a public issue.

## Code of Conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md). Be kind.
