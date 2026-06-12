"""Development server entry point: ``python -m quizms.web``."""

from __future__ import annotations

import os

from . import create_app


def main() -> None:
    app = create_app()
    host = os.environ.get("QUIZMS_HOST", "127.0.0.1")
    port = int(os.environ.get("QUIZMS_PORT", "5000"))
    app.run(host=host, port=port, debug=app.config.get("DEBUG", False))


if __name__ == "__main__":
    main()
