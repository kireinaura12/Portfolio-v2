# Kireina Naura Alifa — Portfolio

Personal portfolio website built with Django. It showcases my profile, experience, projects, and skills, with a private admin mode for managing content.


## Features

- **Profile** with bio, social links, and a CV link
- **Experience** and **Projects** lists, with the tools used shown on each project card
- **Skills** section
- **Admin mode** (superuser only): add, edit, and delete experience, projects, and skills, and update the CV link, all from the site itself
- No public registration. The login page lives at a private path, and every edit/delete endpoint is protected on the server side

## Tech Stack

- Python, Django
- HTML, CSS, JavaScript (Django templates)
- SQLite (local) / PostgreSQL (production)
- WhiteNoise for static files, Gunicorn as the production server

## Getting Started

### Prerequisites

- Python 3.12+
- Git

### Setup

```bash
git clone https://github.com/kireinaura12/Portfolio-v2.git
cd Portfolio-v2

python -m venv venv
# Windows (PowerShell): .\venv\Scripts\Activate.ps1
# macOS / Linux:        source venv/bin/activate

pip install -r requirements.txt
```

### Environment variables

Copy `.env.example` to `.env` and fill in the values:

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key. Generate with `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DEBUG` | `True` for local development, `False` in production |
| `LOGIN_PATH` | Private URL path for the login page (e.g. `masuk-xxxxxxxx`) |
| `ADMIN_PATH` | URL path for the Django admin site |
| `ALLOWED_HOSTS` | Comma-separated hosts, e.g. `localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated origins including `https://` (production) |
| `PRODUCTION` | `True` to use PostgreSQL and production settings |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL credentials (production only) |

Never commit `.env`.

### Run locally

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://localhost:8000/`. To enter admin mode, go to `http://localhost:8000/<LOGIN_PATH>/` and sign in with the superuser account.

## Project Structure

```
├── main/            # App: models, views, forms, URLs
├── portofolio/      # Project settings and root URLs
├── static/          # CSS, images
├── templates/       # HTML templates
├── manage.py
└── requirements.txt
```

## Deployment

1. Set the environment variables above on your hosting platform (`DEBUG=False`, `PRODUCTION=True`, plus the database credentials).
2. Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
3. Start command: `gunicorn portofolio.wsgi`
4. Run `python manage.py migrate` and `python manage.py createsuperuser` against the production database.
