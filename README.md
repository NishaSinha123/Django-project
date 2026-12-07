# CivicBridge

CivicBridge is a Django platform where citizens surface societal challenges and universities, industry, and community partners collaborate on practical solutions.

## Features

- Custom role-aware accounts for citizens, universities, industry, and moderators.
- Organization profiles with moderator-controlled verification.
- Challenge submission, moderation, search, filters, pagination, comments, and one-vote-per-user support.
- University and industry proposals with owner/moderator decisions and automatic project creation.
- Project teams, milestones, progress updates, industry partnership requests, and completion tracking.
- In-app notifications for challenge approval, new proposals, proposal acceptance, and partner requests.
- Role-specific dashboards and challenge/project analytics.
- Django REST Framework endpoints for challenges, proposals, and projects.
- Django admin actions for challenge review and organization verification.

## Requirements

- Python 3.11 or newer
- pip

SQLite is the default database. PostgreSQL can be selected with the environment variables shown in `.env.example`.

## Setup

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py makemigrations accounts challenges collaboration
python manage.py migrate
python manage.py seed_demo_data
python manage.py createsuperuser
python manage.py runserver
```

Visit <http://127.0.0.1:8000/>. The admin site is at <http://127.0.0.1:8000/admin/>.

### macOS / Linux

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python manage.py makemigrations accounts challenges collaboration
python manage.py migrate
python manage.py seed_demo_data
python manage.py createsuperuser
python manage.py runserver
```

`AUTH_USER_MODEL` is configured as `accounts.User`. Always create the initial migrations and run them before creating a superuser or applying application data.

## Demo accounts

The seed command creates the following accounts with the shared password `CivicBridge123!`:

| Username | Role |
| --- | --- |
| `citizen` | Citizen |
| `university` | University |
| `industry` | Industry |
| `moderator` | Admin / Moderator |

The command is safe to rerun: existing sample records are retained and missing records are added. The seeded moderator account is a staff account and can review challenges and organizations in Django admin.

## API

The browsable API is available at `/api/`:

- `/api/challenges/`
- `/api/proposals/`
- `/api/projects/`

Reads are public. Writes require an authenticated session or HTTP Basic credentials. Challenge creation through the API always creates a pending challenge; only moderators can change its status. Proposal creation is limited to university and industry users with an organization profile. Proposal decisions and project lifecycle actions remain in the application workflow.

## Tests

```bash
python manage.py test accounts challenges collaboration
```

## Deploy to Render

The repository includes a `render.yaml` Blueprint for deploying the web service
and PostgreSQL database together. Push this repository to GitHub, then in Render
choose **New + → Blueprint**, connect `NishaSinha123/Django-project`, and apply
the `render.yaml` configuration. Render builds the app, collects static files,
runs database migrations, and starts Gunicorn. Create an admin account from the
service's Shell with `python manage.py createsuperuser` after the first deploy.

The Blueprint selects Render's free web and PostgreSQL plans for a demo. Free
web services can sleep when idle, and free PostgreSQL databases expire after 30
days. Choose a paid PostgreSQL plan in Render for a persistent deployment. Do
not run `seed_demo_data` on a public deployment because it creates accounts
with a shared demo password.
