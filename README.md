# SiteProof

A real Django application for field operations and service assurance.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/. Django is the source of truth: authentication, organisation tenancy, role checks, database records and audit events are enforced by the server.

## Environment

Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, and `DATABASE_URL`. SQLite is used locally; PostgreSQL is supported in production.
