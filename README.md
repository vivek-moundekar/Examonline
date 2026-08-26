# Examonline

Django-based online exam platform — student/teacher accounts, exams, a
question bank with AI-assisted question generation (Groq), results,
analytics, and an AI counselling chat for students.

## Layout

```
Examonline/
├── requirements.txt
├── .env.example          # copy to .env (project root) and fill in real values
├── Procfile               # for Render/Railway/Heroku-style hosts
├── frontend/
│   ├── templates/         # all Django templates (base.html, login, dashboards, ...)
│   └── static/            # CSS/JS/images
└── backend/
    ├── manage.py
    ├── Examonline/         # Django project config (settings, urls, wsgi, asgi)
    ├── accounts/  analytics/  app/  counselling/  exams/
    ├── question_bank/  results/  students/  teachers/   # Django apps
    ├── media/              # user-uploaded files
    └── db.sqlite3          # local dev database
```

Django itself doesn't split "frontend" and "backend" into separate servers
here — it's a server-rendered app, so `frontend/` just holds the HTML
templates and static assets, while `backend/` holds all the Python/Django
code. `settings.py` has been pointed at `frontend/templates` and
`frontend/static` so this split works exactly as before.

## What changed in this cleanup

Your original zip had the whole project accidentally duplicated three times
inside itself. That's been removed — there's now exactly **one** copy of
everything, split into `frontend/` and `backend/` as requested.

Two files also had live Groq API keys hardcoded directly in the source
(`question_bank/ai_generator.py` and `counselling/ai_chat.py`). Both now load
from an environment variable (`GROQ_API_KEY`) instead. **Please
regenerate/revoke the two old keys at https://console.groq.com since they
were exposed in the zip you shared.**

## Local setup

```bash
cd Examonline
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env            # then edit .env with your own values

python backend/manage.py migrate
python backend/manage.py createsuperuser
python backend/manage.py runserver
```

Fill in `.env` (kept at the project root, next to `frontend/` and `backend/`):
- `DJANGO_SECRET_KEY` — generate one with:
  `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
- `GROQ_API_KEY` — from https://console.groq.com (needed for AI question
  generation and the counselling chat; the rest of the site works without it)

## Deploying

The app is 12-factor style: secrets/environment come from `.env` / real
environment variables, static files are served via WhiteNoise, and it ships
with a `Procfile` (`gunicorn --chdir backend Examonline.wsgi`).

1. Push this folder to a fresh git repo (see below).
2. On your host (Render, Railway, Fly.io, a VPS, etc.) set the environment
   variables from `.env.example` — especially `DJANGO_SECRET_KEY`,
   `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, and `GROQ_API_KEY`.
3. If your host gives you a Postgres database, set `DATABASE_URL` to its
   connection string — the app will use it automatically instead of SQLite.
4. Deploy. Migrations run automatically via the Procfile's `release` step.
   Collect static files once (or add to your build command):
   `python backend/manage.py collectstatic --noinput`

## Starting a clean git repo

```bash
cd Examonline
git init
git add .
git commit -m "Clean, deduplicated Examonline project (frontend/backend split)"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

`backend/db.sqlite3` and `backend/media/` are gitignored — your production
database and uploads shouldn't live in git.
