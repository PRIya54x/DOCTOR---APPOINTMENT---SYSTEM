# Carewell Doctor Appointment System

A Django and SQLite application for doctor discovery, patient bookings, clinician availability, and appointment management.

## Requirements

- Python 3.10 or newer
- Internet access when loading the Bootstrap 5 stylesheet and JavaScript bundle from the CDN

## Setup on Windows PowerShell

Run these commands from the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the patient and clinician website. Administrators sign in separately at `http://127.0.0.1:8000/admin-panel/login/`; create the first administrator with `createsuperuser`. The admin portal can add doctor accounts and view/filter all appointments.

## First-use workflow

1. Starter specialties are added automatically.
2. Sign in to the admin portal and add doctors; approved doctors appear in the public directory.
3. From the admin dashboard, open a doctor's availability and add future appointment times. Doctors can also manage their own availability from the clinician workspace.
4. Patients can choose a specialty, browse matching doctors, open a doctor profile, and book an available time.
5. Appointments are confirmed automatically when patients book. They appear in the patient history, doctor's workspace, and admin dashboard; patients or admins can cancel future bookings.

The separate admin portal provides doctor creation, availability management, and an appointment overview with status filters. Administrators can cancel future pending or accepted appointments from the overview. Django admin remains available at `/admin/` for administrative maintenance.

## Tests and checks

```powershell
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
```

## Project layout

- `accounts/`: custom user model, roles, registration, and access control
- `doctors/`: specializations, profiles, discovery, and availability
- `appointments/`: booking, cancellation, doctor decisions, and appointment history
- `core/`: public homepage
- `templates/`: shared and feature-specific Django templates
- `static/`: responsive CSS

SQLite is configured by default. The custom user model is included in the initial accounts migration; apply migrations before creating application data.