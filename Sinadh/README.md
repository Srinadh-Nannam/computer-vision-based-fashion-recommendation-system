# Pathway — Job Application Tracker

A responsive Django job-search workspace for tracking applications, interviews, profile details, and reminders.

## Run locally (Windows PowerShell)

From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Create an account from the landing page or sign in with the superuser. The admin interface is at `/admin/`.

The development email backend prints password-reset emails to the server console. Bootstrap and Chart.js are loaded from their CDNs, so those assets require internet access. Set `DJANGO_EMAIL_BACKEND` to a configured Django email backend to send password reset messages outside development. For deployment, provide a unique `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=0`, and configure `DJANGO_ALLOWED_HOSTS`.

## Main routes

- `/` — landing page
- `/register/`, `/accounts/login/` — registration and login
- `/dashboard/` — personalized overview and charts
- `/applications/` — searchable, filterable, paginated applications
- `/applications/add/` — create an application
- `/interviews/`, `/interviews/add/` — interview schedule and form
- `/reports/`, `/reports/export/` — analytics and CSV export
- `/notifications/` — reminders and updates
- `/profile/` — profile editor

All application, interview, profile, and notification data is associated with the signed-in user. Form submissions use Django CSRF protection; deleting an application and marking notifications read require POST requests.

## Tests

```powershell
python manage.py test tracker
python manage.py check
```
