"""Shared fixtures: every test gets an isolated SQLite database."""

from __future__ import annotations

from pathlib import Path

import pytest

from quizms.config import Config
from quizms.db import Database
from quizms.repositories import (
    ParticipantRepository,
    QuestionRepository,
    ScoreRepository,
)
from quizms.web import create_app


@pytest.fixture()
def config(tmp_path: Path) -> Config:
    return Config(
        db_engine="sqlite",
        sqlite_path=tmp_path / "test.db",
        secret_key="test-secret-key",
    )


@pytest.fixture()
def db(config: Config) -> Database:
    database = Database(config)
    database.init_schema()
    return database


@pytest.fixture()
def questions(db: Database) -> QuestionRepository:
    return QuestionRepository(db)


@pytest.fixture()
def participants(db: Database) -> ParticipantRepository:
    return ParticipantRepository(db)


@pytest.fixture()
def scores(db: Database) -> ScoreRepository:
    return ScoreRepository(db)


@pytest.fixture()
def app(config: Config):
    flask_app = create_app(config)
    flask_app.config["TESTING"] = True
    return flask_app


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def csrf_client(app):
    """Test client with a helper that posts forms with a valid CSRF token."""
    client = app.test_client()

    def post_form(path: str, data: dict | None = None, **kwargs):
        with client.session_transaction() as session:
            session["_csrf_token"] = "test-token"
        payload = {"_csrf_token": "test-token", **(data or {})}
        return client.post(path, data=payload, **kwargs)

    client.post_form = post_form
    return client
