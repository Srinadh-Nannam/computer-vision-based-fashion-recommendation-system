# Job Application Tracker

A server-rendered Django application for keeping job applications, interview schedules, follow-up reminders, profile information, and monthly activity together. The project is named `job_application_tracker` and the Django settings package is `jobtracker`.

## Architecture

- **`accounts`** uses Django's built-in `User`, standard password hashing/validators, login/logout, password reset/change views, and a one-to-one `UserProfile`.
- **`applications`** owns job records. Every application has a required `user` foreign key, and all application views/export/report queries scope records to the signed-in user.
- **`interviews`** stores rounds and schedule details under a job application. Access is authorized through `application__user`.
- **`notifications`** stores user-owned interview and follow-up reminders and read state. Reminder records are synchronized when an application follow-up date or interview schedule is saved.
- **Templates** are in `templates/`, with shared layout and static CSS in `static/`. Django forms handle validation and CSRF tokens protect all form posts.
- **JavaScript** in `static/js/app.js` enhances the application filters by submitting selected filters immediately; the filter form still works without JavaScript.
- **MySQL** is the default database backend. Set `DB_ENGINE=sqlite` only for local testing without a running MySQL server.

## Requirements and installation (Windows PowerShell)

Install Python 3.10+ and MySQL Server. Create a database and a dedicated MySQL account in MySQL Workbench, then run:

```sql
CREATE DATABASE job_tracker_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'jobtracker_user'@'localhost' IDENTIFIED BY 'choose-a-strong-password';
GRANT ALL PRIVILEGES ON job_tracker_db.* TO 'jobtracker_user'@'localhost';
FLUSH PRIVILEGES;
```

In PowerShell, from this project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set environment variables in the active PowerShell session to the values used by MySQL Workbench:

```powershell
$env:SECRET_KEY = "a-long-random-secret-for-local-development"
$env:DB_NAME = "job_tracker_db"
$env:DB_USER = "jobtracker_user"
$env:DB_PASSWORD = "choose-a-strong-password"
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3306"
$env:DB_ENGINE = "mysql"
```

The application reads configuration from environment variables. `.env.example` documents the variables but is deliberately not auto-loaded; PowerShell, deployment configuration, or a secret manager should supply them. Avoid using the development fallback secret in production.

`PyMySQL` is installed as the MySQL DB-API driver by `jobtracker/__init__.py`; it avoids requiring a native Windows compiler toolchain for `mysqlclient`.

## Migrations and running

From the project directory with the virtual environment active and MySQL running:

```powershell
python manage.py check
python manage.py makemigrations accounts applications interviews notifications
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Admin is at `/admin/`. In local development password-reset emails are printed to the runserver console; configure a production email backend and SMTP credentials through environment variables before deployment.

For checks without MySQL, set `$env:DB_ENGINE = "sqlite"` before running `manage.py`; this uses `db.sqlite3` and does not change the default MySQL setup.

## Features and URL map

- `/accounts/register/`, `/accounts/login/`, `/accounts/logout/`: registration and authentication.
- `/accounts/profile/`, `/accounts/password-change/`, `/accounts/password-reset/`: profile, avatar, and password workflows.
- `/`: private dashboard with status totals, recent applications, next interviews, and monthly counts.
- `/applications/`: search company/title/location, filter status/type, sort date/company, paginate, and export CSV at `/applications/export/csv/`.
- `/applications/add/`, `/applications/<id>/`, `/applications/<id>/edit/`, `/applications/<id>/delete/`: application CRUD.
- `/interviews/application/<id>/add/`: schedule a round; interview links support editing and deletion.
- `/notifications/`: see interview/follow-up reminders and mark them read.

The application is HTML-template based (not a JSON API). Django ORM model forms provide server-side validation. The CSV report includes all applications belonging only to the current user.

## Data relationships

- Django `User` 1—1 `UserProfile`.
- Django `User` 1—many `JobApplication`.
- `JobApplication` 1—many `Interview`.
- Django `User` 1—many `Notification`; notifications can optionally reference an application or interview. Deleting the user cascades; deleting an application or interview preserves its notification history with its optional relation cleared.

The app validates ownership on detail, update, delete, interview, reminder, and export routes; an authenticated user receives 404 for another user's record rather than record data.

## Project map

```text
manage.py                         Django command-line entry point
jobtracker/settings.py            App, middleware, auth, static, and database configuration
jobtracker/urls.py                Root route map and development media serving
accounts/                         Registration, profile, password flows, profile model/admin
applications/                     Job model/forms, dashboard, search, CRUD, CSV, tests
interviews/                       Interview model/forms and owner-scoped schedule CRUD
notifications/                    Reminder model, sync helpers, unread views/context processor
templates/base.html               Shared navigation, messages, stylesheet/script loading
templates/accounts/               Auth, profile, and password templates
templates/applications/           Dashboard and application templates
templates/interviews/             Interview form and confirmation
templates/notifications/           Reminder list/read controls
static/css/app.css                Responsive UI styles
static/js/app.js                  Progressive filter interaction
```

## Tests

```powershell
python manage.py test applications
```

Tests cover unauthenticated dashboard access, per-user application isolation, create ownership and reminder creation, and interview ownership checks. They use Django's configured database; choose SQLite for quick local testing if MySQL is not available.
