# Deployment Guide

## 1. Prepare configuration

Create a `.env` (or set real environment variables):

```bash
QUIZMS_SECRET_KEY=<output of: python -c "import secrets; print(secrets.token_hex(32))">
QUIZMS_DB_ENGINE=sqlite            # or mysql
QUIZMS_SQLITE_PATH=/var/lib/quizms/quizms.db
QUIZMS_DEBUG=false
```

For MySQL, also set `QUIZMS_MYSQL_HOST/PORT/USER/PASSWORD/DATABASE` and install the extra: `pip install "quizms[mysql]"` — use a database account with only the privileges it needs (SELECT/INSERT/UPDATE/DELETE on the three tables).

## 2. Serve with a WSGI server

Never use the Flask dev server in production.

### Waitress (Windows & Linux)

```bash
pip install -e ".[prod]"
waitress-serve --host 0.0.0.0 --port 8000 --call quizms.web:create_app
```

### Gunicorn (Linux)

```bash
pip install gunicorn
gunicorn -w 2 -b 0.0.0.0:8000 "quizms.web:create_app()"
```

## 3. Reverse proxy + HTTPS

Terminate TLS at nginx/Caddy and proxy to the WSGI port. Example (Caddy):

```
quiz.example.com {
    reverse_proxy 127.0.0.1:8000
}
```

## 4. Run as a service (systemd example)

```ini
[Unit]
Description=QuizMS dashboard
After=network.target

[Service]
User=quizms
WorkingDirectory=/opt/quizms
EnvironmentFile=/opt/quizms/.env
ExecStart=/opt/quizms/.venv/bin/waitress-serve --host 127.0.0.1 --port 8000 --call quizms.web:create_app
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

## 5. Pre-launch checklist

- [ ] Fixed `QUIZMS_SECRET_KEY` set (sessions/CSRF survive restarts and multiple workers)
- [ ] `QUIZMS_DEBUG=false`
- [ ] HTTPS in front of the app
- [ ] Database file/account permissions restricted
- [ ] Backups: copy the SQLite file or dump MySQL on a schedule
- [ ] CI green on the deployed commit

## Platform notes

- **Render / Railway / Fly.io**: use the gunicorn command above as the start command; set env vars in the dashboard. SQLite needs a persistent volume — otherwise use MySQL/managed DB.
- **PythonAnywhere**: point the WSGI file at `from quizms.web import create_app; application = create_app()`.
