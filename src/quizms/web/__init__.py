"""Flask web dashboard for QuizMS.

Run a development server with:

    python -m quizms.web

or in production behind a WSGI server:

    waitress-serve --call quizms.web:create_app
"""

from __future__ import annotations

import secrets

from flask import Flask, render_template, request, session

from ..config import Config
from ..db import Database
from ..repositories import (
    ParticipantRepository,
    QuestionRepository,
    ScoreRepository,
)


def create_app(config: Config | None = None) -> Flask:
    """Application factory used by tests, the dev server, and WSGI."""
    config = config or Config.from_env()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = config.secret_key
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024  # forms only; reject big bodies

    db = Database(config)
    db.init_schema()
    app.extensions["quizms_db"] = db
    app.extensions["quizms_questions"] = QuestionRepository(db)
    app.extensions["quizms_participants"] = ParticipantRepository(db)
    app.extensions["quizms_scores"] = ScoreRepository(db)

    _register_csrf(app)
    _register_blueprints(app)
    _register_error_pages(app)

    @app.context_processor
    def inject_globals() -> dict:
        from .. import __version__

        return {"app_version": __version__}

    return app


# -- CSRF -------------------------------------------------------------------


def _register_csrf(app: Flask) -> None:
    """Lightweight session-token CSRF protection for all POST forms."""

    @app.before_request
    def verify_csrf_token() -> tuple[str, int] | None:
        if request.method == "POST":
            token = session.get("_csrf_token")
            sent = request.form.get("_csrf_token")
            if not token or not sent or not secrets.compare_digest(token, sent):
                return render_template("errors/403.html"), 403
        return None

    @app.context_processor
    def inject_csrf_token() -> dict:
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_hex(32)
        return {"csrf_token": session["_csrf_token"]}

    @app.after_request
    def set_security_headers(response):  # type: ignore[no-untyped-def]
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'",
        )
        return response


def _register_blueprints(app: Flask) -> None:
    from .views import bp

    app.register_blueprint(bp)


def _register_error_pages(app: Flask) -> None:
    @app.errorhandler(404)
    def not_found(_error):  # type: ignore[no-untyped-def]
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):  # type: ignore[no-untyped-def]
        return render_template("errors/500.html"), 500
