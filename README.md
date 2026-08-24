# Django HR & Payroll ERP Backend

A robust RESTful backend API built with **Django** and **Django REST Framework (DRF)** designed to automate Human Resource Management (HRM) and payroll processing operations.

---

## 🚀 Key Features

### 👨‍💼 HR Management
* **Employee Profiles**: Manage personal details, job titles, department assignments, and emergency contacts.
* **Attendance Tracking**: Record daily check-ins, check-outs, and overtime.
* **Leave Management**: Submit leave requests, track remaining leave balances, and manage approval workflows.
* **Role-Based Access Control (RBAC)**: Distinct permissions for HR Administrators, Managers, and regular Employees.

---

## 🛠 Tech Stack

* **Language**: Python 3.10+
* **Framework**: Django & Django REST Framework (DRF)
* **Authentication**: JWT (`djangorestframework-simplejwt`) / Session Auth
* **Database**: MySQL (Production & Development)
* **Web Server / WSGI**: Nginx & Gunicorn
* **API Documentation**: Swagger UI / ReDoc (via `drf-spectacular` or `drf-yasg`)

---

## 📋 Prerequisites

Before setting up the project, ensure you have installed:
* [Python 3.10+](https://www.python.org/downloads/)
* `pip` (Python package installer)
* `git`
* [Docker & Docker Compose](https://docs.docker.com/get-docker/) *(optional, for containerized deployment)*

---

## ⚙️ Complete Step-by-Step Local Setup

### Step 1: Clone the Repository
Open your terminal and clone the repo to your machine:
```bash
git clone https://github.com/abhi2404/Backend_django_ERP_project.git
cd Backend_django_ERP_project
```

### Step 2: Create & Activate a Virtual Environment
Isolate your Python environment to manage packages cleanly without system-level conflicts:

* **Linux / macOS:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

* **Windows (Command Prompt):**
  ```cmd
  python -m venv venv
  venv\Scripts\activate
  ```

* **Windows (PowerShell):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```

### Step 3: Install Project Dependencies
Ensure your virtual environment is active (`(venv)` will show in your terminal prompt), then upgrade `pip` and install all required project packages:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Create a file named `.env` in the root directory of your project (in the same folder where `manage.py` lives) and set your custom environment configurations:

```env
# Core Django Configuration
SECRET_KEY=django-insecure-your-custom-secret-key-here
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# MySQL Database Configuration
DB_ENGINE=django.db.backends.mysql
DB_NAME=hr_payroll_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=3306
```

### Step 5: Run Database Migrations
Build database tables for user management, HR attributes, attendance tracking, leave requests, and payroll calculations:

```bash
# Generate migration files for any updated models
python manage.py makemigrations

# Apply migrations to create database tables
python manage.py migrate
```

### Step 6: Create an Administrative User
Create a superuser account to gain full administrative permissions for the backend system:

```bash
python manage.py createsuperuser
```
Follow the interactive prompts in your terminal to define your admin credentials (**Username**, **Email address**, and **Password**).

### Step 7: Launch the Development Server
Start the local development server:
```bash
python manage.py runserver
```

Open your browser and navigate to:
* **Django Admin Panel**: `http://127.0.0.1:8000/admin/`
* **API Endpoints Root**: `http://127.0.0.1:8000/api/`


---

## 📌 Core API Endpoints Summary

| Category | Endpoint | Method | Description |
| :--- | :--- | :--- | :--- |
| **Auth** | `/api/auth/login/` | `POST` | User authentication & JWT token generation |
| **Auth** | `/api/auth/refresh/` | `POST` | Refresh access token |
| **HR** | `/api/hr/employees/` | `GET`, `POST` | List and create employee records |
| **HR** | `/api/hr/employees/<id>/` | `GET`, `PUT`, `DELETE` | Retrieve, update, or remove an employee |
| **HR** | `/api/hr/attendance/` | `GET`, `POST` | Log and review attendance records |
| **HR** | `/api/hr/leaves/` | `GET`, `POST`, `PATCH` | Apply for leaves and manage approval statuses |
| **Payroll** | `/api/payroll/salary-structures/` | `GET`, `POST` | Define base salary, allowances, & deductions |
| **Payroll** | `/api/payroll/process/` | `POST` | Trigger bulk payroll generation |
| **Payroll** | `/api/payroll/slips/` | `GET` | View itemized employee payslips |

---

## 🧪 Testing & Code Quality

### Step 1: Run Automated Tests
```bash
python manage.py test
```

### Step 2: Check Code Formatting & Linting
```bash
flake8 .
black --check .
```

---

## 💾 Database Backup & Restore Steps

### Backup Database (MySQL)
```bash
mysqldump -u root -p hr_payroll_db > backup.sql
```

### Restore Database (MySQL)
```bash
mysql -u root -p hr_payroll_db < backup.sql
```

---

## 🚀 Production Deployment Steps (Ubuntu/Nginx)

### Step 1: Collect Static Files
```bash
python manage.py collectstatic --noinput
```

### Step 2: Run with Gunicorn
```bash
gunicorn core.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

### Step 3: Nginx Reverse Proxy Configuration Sample
```nginx
server {
    listen 80;
    server_name your_domain_or_ip;

    location /static/ {
        alias /path/to/Backend_django_ERP_project/staticfiles/;
    }

    location /media/ {
        alias /path/to/Backend_django_ERP_project/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

---

## 🔄 Git Workflow Steps

### Step 1: Adding the README File to Git
```bash
git add README.md
git commit -m "docs: add comprehensive README with setup, docker, and production steps"
git push origin main
```

### Step 2: Branch & Feature Workflow
```bash
git checkout -b feature/your-feature-name
# Make code edits...
git add .
git commit -m "feat: implement your feature details"
git push origin feature/your-feature-name
```

---
