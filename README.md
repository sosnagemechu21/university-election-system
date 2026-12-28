# Admas University Student Union Election

Django web app with three apps:

| App | What it does |
| --- | --- |
| `students` | Register, log in, vote |
| `nominees` | Election dates, nominee photos, qualities, videos |
| `results` | Turnout, and winners after voting closes |

## Run it on your computer (Python 3.10+)

```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

export DJANGO_DEBUG=1              # Windows PowerShell: $env:DJANGO_DEBUG="1"
python manage.py makemigrations students nominees results
python manage.py migrate           # also creates the 7 campuses
python manage.py createsuperuser   # your admin account
python manage.py test
python manage.py runserver
```

Site: http://127.0.0.1:8000 · Admin: http://127.0.0.1:8000/admin

Commit the `migrations/` folders that `makemigrations` creates.

## Running an election

1. Admin → **Elections** → add one (start and end 2 to 3 days apart, Addis Ababa time).
2. Admin → **Nominees** → add one per campus, with photo, qualities and video (mp4 or webm).
3. Approve voters:
   - import the registrar list: `python manage.py import_students list.csv`
     (columns `student_id,full_name,campus`), **before** students register; or
   - Admin → **Students** → check ID cards, select, *Approve*.
4. Admin → **Students** → filter "has voted" to see who has not voted yet.
5. Winners appear on `/results/` when the end time passes.

## What is stored

Per student: full name, student ID, program (TVET/degree), department, campus,
a hashed password, approval status and account dates. Who voted is stored apart
from the votes, so the vote table does not say who chose whom.

## Optional: copy to Google Sheets

The database (SQLite, a free file) stays the real record. To also see students and
nominees in a sheet, follow the notes at the top of `google_sheets/Code.gs`, then set
`SHEETS_WEBHOOK_URL` (the web app address) and `SHEETS_SECRET` before starting Django.
Keep the sheet private. Passwords and votes are never sent. The "Approve selected"
button does not update the sheet.

## Before going online

- Set `DJANGO_SECRET_KEY` (long and random), `DJANGO_ALLOWED_HOSTS`, and leave `DJANGO_DEBUG` unset.
- Use HTTPS.
- Run `python manage.py collectstatic`; have the web server serve `/static/` and `/media/`.
- Back up `db.sqlite3`, and limit who can reach the server and admin account.
- Name and ID are not secrets. For a strict election, check ID cards before approving.
