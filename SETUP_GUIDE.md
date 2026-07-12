# Step-by-Step Setup Guide
# Hostel Room Allocation & Complaint Management System

---

## PART 1 — Prerequisites

Install the following on your machine before starting:

| Tool           | Version     | Download                              |
|----------------|-------------|---------------------------------------|
| Python         | 3.10+       | https://python.org/downloads/         |
| MySQL          | 8.0+        | https://dev.mysql.com/downloads/      |
| Git            | Any         | https://git-scm.com/                  |

---

## PART 2 — Project Setup (One-Time)

### Step 1 — Create your project folder

```bash
mkdir hostel_project
cd hostel_project
```

### Step 2 — Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

If mysqlclient fails on Windows, use PyMySQL instead:
```bash
pip install PyMySQL
```
Then add this to the top of `hostel_mgmt/settings.py`:
```python
import pymysql
pymysql.install_as_MySQLdb()
```

---

## PART 3 — Database Setup

### Step 4 — Create MySQL database and user

Open MySQL Workbench or MySQL Shell and run:

```sql
CREATE DATABASE hostel_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'hostel_user'@'localhost' IDENTIFIED BY 'your_password_here';
GRANT ALL PRIVILEGES ON hostel_db.* TO 'hostel_user'@'localhost';
FLUSH PRIVILEGES;
```

### Step 5 — Update settings.py with your credentials

Open `hostel_mgmt/settings.py` and update:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'hostel_db',
        'USER': 'hostel_user',
        'PASSWORD': 'your_password_here',  # ← change this
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

---

## PART 4 — Django Project Initialization

### Step 6 — Create the Django project structure

```bash
django-admin startproject hostel_mgmt .
```

### Step 7 — Create all app modules

```bash
python manage.py startapp students
python manage.py startapp rooms
python manage.py startapp fees
python manage.py startapp complaints
python manage.py startapp visitors
```

### Step 8 — Copy model files

Copy the provided model files into each app directory:
- `students/models.py`   — Student custom user model
- `rooms/models.py`      — Room and Allocation models
- `fees/models.py`       — FeeRecord + PDF receipt logic
- `complaints/models.py` — Complaint model and views
- `visitors/models.py`   — VisitorLog model

### Step 9 — Add urls.py to each app

Create `students/urls.py`:
```python
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterView.as_view()),
    path('profile/', views.ProfileView.as_view()),
    path('', views.StudentListView.as_view()),
    path('admin/stats/', views.AdminStatsView.as_view()),
]
```

Repeat similarly for rooms, fees, complaints, visitors.

### Step 10 — Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

Expected output: You will see Django creating all 6 tables plus auth tables.

### Step 11 — Create a superuser (Admin account)

```bash
python manage.py createsuperuser
```

Enter:
- Email: admin@hostel.com (you can choose your own email here)
- Name: Admin (you can choose your own name here)
- Password: (choose a strong password)

### Step 12 — Start the development server

```bash
python manage.py runserver
```

Open your browser at: http://127.0.0.1:8000/admin/
Log in with your superuser credentials.

---

## PART 5 — Production Deployment (Optional)

### Step 13 — Prepare for deployment

```bash
# Collect static files
python manage.py collectstatic

# Set in settings.py:
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', '192.168.x.x']
SECRET_KEY = 'use-a-real-random-key-here'
```

### Step 14 — Run with Gunicorn

```bash
pip install gunicorn
gunicorn hostel_mgmt.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

### Step 15 — Nginx config (Linux server)

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location /static/ {
        alias /path/to/hostel_project/staticfiles/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Quick Reference — All API Endpoints

| Method | Endpoint                          | Auth      | Description                    |
|--------|-----------------------------------|-----------|--------------------------------|
| POST   | /api/students/register/           | Public    | Register new student           |
| POST   | /api/auth/token/                  | Public    | Login, get JWT tokens          |
| POST   | /api/auth/token/refresh/          | Public    | Refresh access token           |
| GET    | /api/students/profile/            | Student   | View own profile               |
| GET    | /api/students/                    | Admin     | List all students              |
| GET    | /api/rooms/                       | Student   | List available rooms           |
| POST   | /api/rooms/                       | Admin     | Create new room                |
| POST   | /api/rooms/allocations/           | Admin     | Allocate room to student       |
| GET    | /api/fees/                        | Student   | View own fee records           |
| POST   | /api/fees/{id}/pay/               | Student   | Mock payment                   |
| GET    | /api/fees/{id}/receipt/           | Student   | Download PDF receipt           |
| POST   | /api/complaints/                  | Student   | Submit complaint               |
| GET    | /api/complaints/                  | Both      | List complaints                |
| PATCH  | /api/complaints/{id}/status/      | Admin     | Update complaint status        |
| POST   | /api/visitors/checkin/            | Admin     | Log visitor check-in           |
| POST   | /api/visitors/checkout/{id}/      | Admin     | Log visitor check-out          |
| GET    | /api/students/admin/stats/        | Admin     | Dashboard summary stats        |

---

## Troubleshooting

**Error: `django.db.utils.OperationalError: (2002) Can't connect to MySQL`**
→ Make sure MySQL service is running. On Windows: Services → MySQL80 → Start

**Error: `ModuleNotFoundError: No module named 'mysqlclient'`**
→ Run `pip install mysqlclient` or use PyMySQL as described in Step 3

**Error: `403 Forbidden` when creating rooms**
→ You are using a student token. Log in as the admin user instead.

