# Medical Store Management System

A Django + SQLite implementation based on the uploaded Medical Store Management System report.

## Features
- User registration, login and logout
- Admin and Staff roles (new registrations are Staff)
- Medicine CRUD, batch tracking, stock quantity, price and expiry
- Search and low-stock/expired medicine indicators
- Billing with multiple medicine line items
- Automatic stock deduction when a bill is created
- Sales/bill history and printable bill page
- Django admin site

## Setup (Windows)
```bash
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
py manage.py makemigrations store
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```
Open http://127.0.0.1:8000/

## First admin user
Create a superuser using `createsuperuser`. Superusers automatically have Admin access.
To promote another account, sign in as superuser at `/admin/`, open Users, and set its role to `ADMIN`.

## Notes
- SQLite database is created automatically as `db.sqlite3` after migrations.
- The app uses Django's password hashing and CSRF protection.
- Only Admin users can add/edit/delete medicines or access user management.
- Staff users can view medicines and create/view bills.
