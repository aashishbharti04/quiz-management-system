"""Application configuration loaded from environment variables.

All settings are read from the environment (optionally via a ``.env``
file) so that no credentials or machine-specific paths live in source
control. See ``.env.example`` at the repository root for every knob.
"""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path

try:  # optional dependency; the app works without it
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

# Repository root when running from a checkout; falls back to CWD when
# the package is installed site-wide.
_PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_env_file() -> None:
    if load_dotenv is None:
        return
    env_file = _PROJECT_ROOT / ".env"
    if env_file.exists():
        load_dotenv(env_file)
    else:
        load_dotenv()


@dataclass(frozen=True)
class Config:
    """Resolved runtime configuration."""

    db_engine: str = "sqlite"
    sqlite_path: Path = _PROJECT_ROOT / "data" / "quizms.db"
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = ""
    mysql_database: str = "quiz_comp"
    secret_key: str = field(default_factory=lambda: secrets.token_hex(32))
    debug: bool = False

    @classmethod
    def from_env(cls) -> Config:
        _load_env_file()
        engine = os.environ.get("QUIZMS_DB_ENGINE", "sqlite").strip().lower()
        if engine not in {"sqlite", "mysql"}:
            raise ValueError(f"Unsupported QUIZMS_DB_ENGINE={engine!r}; use 'sqlite' or 'mysql'.")
        sqlite_path = Path(os.environ.get("QUIZMS_SQLITE_PATH", str(cls.sqlite_path))).expanduser()
        return cls(
            db_engine=engine,
            sqlite_path=sqlite_path,
            mysql_host=os.environ.get("QUIZMS_MYSQL_HOST", cls.mysql_host),
            mysql_port=int(os.environ.get("QUIZMS_MYSQL_PORT", cls.mysql_port)),
            mysql_user=os.environ.get("QUIZMS_MYSQL_USER", cls.mysql_user),
            mysql_password=os.environ.get("QUIZMS_MYSQL_PASSWORD", ""),
            mysql_database=os.environ.get("QUIZMS_MYSQL_DATABASE", cls.mysql_database),
            secret_key=os.environ.get("QUIZMS_SECRET_KEY") or secrets.token_hex(32),
            debug=os.environ.get("QUIZMS_DEBUG", "").strip().lower() in {"1", "true", "yes"},
        )
