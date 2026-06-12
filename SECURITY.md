# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 1.x     | ✅        |
| 0.x (legacy scripts) | ❌ |

## Reporting a vulnerability

Please **do not open a public issue** for security problems.

Email **aashish@marketdoctorsonline.com** with:

- A description of the vulnerability and its impact.
- Steps to reproduce (proof of concept if possible).
- Any suggested fix.

You can expect an acknowledgement within **72 hours** and a status update within **7 days**. Once a fix is released, you'll be credited in the changelog unless you prefer to stay anonymous.

## Security measures in this project

- All SQL statements are parameterized — no string-built queries.
- Server-side validation on every write path.
- CSRF tokens on all state-changing forms.
- Security headers: Content-Security-Policy, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`.
- Secrets and database credentials come from environment variables, never source code.
- Jinja2 auto-escaping protects against XSS in rendered templates.

## Hardening checklist for deployments

- Set a fixed, random `QUIZMS_SECRET_KEY`.
- Run behind HTTPS (reverse proxy such as nginx or Caddy).
- Keep `QUIZMS_DEBUG=false` in production.
- Restrict database accounts to the minimum required privileges.
