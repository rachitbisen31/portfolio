# Liquid Glass Portfolio (Flask + PostgreSQL)

## Run locally
1. `python -m venv venv && source venv/bin/activate` then `pip install -r requirements.txt`
2. Create a database: `createdb portfolio`, then optionally `psql portfolio -f schema.sql` (tables are also auto-created on start).
3. `cp .env.example .env` and set SECRET_KEY, DATABASE_URL, ADMIN_USERNAME, ADMIN_PASSWORD.
4. `python app.py` and open http://127.0.0.1:5000. Admin: /admin
5. Put your resume at `static/resume.pdf` to enable preview and download.

## Deploy on Render
1. Push to GitHub. Create a Render PostgreSQL instance and copy its Internal Database URL.
2. New Web Service: build `pip install -r requirements.txt`, start `gunicorn app:app`.
3. Set env vars: SECRET_KEY, DATABASE_URL, ADMIN_USERNAME, ADMIN_PASSWORD, FLASK_ENV=production.

## Notes
- The three sample projects are labelled placeholders; edit or delete them in the dashboard.
- Name, bio and other text default to placeholders; set them in the dashboard.
- Skill cards show names only, with no invented proficiency levels.
