"""Database access layer.

Provides a thin engine-agnostic wrapper around SQLite (default, zero
setup) and MySQL (the engine used by the original project). All SQL in
the codebase is written once using ``?`` placeholders and translated to
the MySQL paramstyle automatically, and every statement is fully
parameterized — no user input is ever interpolated into SQL strings.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from typing import Any

from .config import Config

# Schema is expressed in portable SQL. The original project used tables
# `questions1`, `participants` and `scores`; the question table was
# renamed to `questions` (see CHANGELOG for the one-line migration).
_SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS questions (
        question_no   INTEGER PRIMARY KEY,
        description   TEXT      NOT NULL,
        option_a      TEXT      NOT NULL,
        option_b      TEXT      NOT NULL,
        option_c      TEXT      NOT NULL,
        option_d      TEXT      NOT NULL,
        answer        VARCHAR(1) NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS participants (
        reg_no        INTEGER PRIMARY KEY,
        name          VARCHAR(100) NOT NULL,
        age_group     INTEGER      NOT NULL,
        city          VARCHAR(100) NOT NULL,
        appearances   INTEGER      NOT NULL DEFAULT 0
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS scores (
        reg_no           INTEGER PRIMARY KEY,
        participant_name VARCHAR(100) NOT NULL,
        score            INTEGER      NOT NULL,
        total_correct    INTEGER      NOT NULL,
        total_wrong      INTEGER      NOT NULL,
        total_attempted  INTEGER      NOT NULL
    )
    """,
)


class Database:
    """Engine-agnostic database handle with a uniform query API."""

    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config.from_env()
        self._engine = self.config.db_engine

    # -- connection management -------------------------------------------

    def _connect(self) -> Any:
        if self._engine == "mysql":
            import mysql.connector  # imported lazily: optional dependency

            return mysql.connector.connect(
                host=self.config.mysql_host,
                port=self.config.mysql_port,
                user=self.config.mysql_user,
                password=self.config.mysql_password,
                database=self.config.mysql_database,
            )
        self.config.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.config.sqlite_path)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @contextmanager
    def connection(self) -> Iterator[Any]:
        conn = self._connect()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # -- query helpers -----------------------------------------------------

    def _adapt(self, sql: str) -> str:
        # SQL is authored with the sqlite '?' paramstyle; MySQL uses '%s'.
        return sql.replace("?", "%s") if self._engine == "mysql" else sql

    def execute(self, sql: str, params: Sequence[Any] = ()) -> int:
        """Run a write statement; returns the affected row count."""
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(self._adapt(sql), tuple(params))
            return cur.rowcount

    def query(self, sql: str, params: Sequence[Any] = ()) -> list[tuple]:
        """Run a read statement; returns all rows."""
        with self.connection() as conn:
            cur = conn.cursor()
            cur.execute(self._adapt(sql), tuple(params))
            return cur.fetchall()

    def query_one(self, sql: str, params: Sequence[Any] = ()) -> tuple | None:
        rows = self.query(sql, params)
        return rows[0] if rows else None

    # -- lifecycle -----------------------------------------------------------

    def init_schema(self) -> None:
        """Create all tables if they do not exist yet (idempotent)."""
        with self.connection() as conn:
            cur = conn.cursor()
            for statement in _SCHEMA:
                cur.execute(statement)
