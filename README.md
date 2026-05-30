# Lunch Tracker System

Backend API for office lunch management. Employees log in, apply for lunch, and admins view or export reports.

**Stack:** Django · Django REST Framework · PostgreSQL

---

## Setup (Beginner Steps)

### 1. Prerequisites
- Python 3.12+
- PostgreSQL installed and running

### 2. Install

```powershell
cd lunch_tracking_system
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Create Database

In PostgreSQL:

```sql
CREATE DATABASE lunch_tracker;
```

Update database settings in `core/settings.py` if your username/password is different.

### 4. Run Migrations

```powershell
python manage.py migrate
```

### 5. Start Server

```powershell
python manage.py runserver
```

Server runs at: `http://127.0.0.1:8000`

---

## Features Covered

| Feature | Status |
|---|---|
| Add / edit / delete / list employees | ✅ |
| Set employee as Admin (`is_admin`) | ✅ |
| Login / logout with email & password | ✅ |
| Apply for lunch (Veg, Non-Veg, No Lunch) | ✅ |
| Cannot change lunch after applying | ✅ |
| Admin report (SN, Date, Employee, Remarks) | ✅ |
| Default "No Lunch" if employee did not apply | ✅ |
| Date range report | ✅ |
| Export report to Excel & PDF | ✅ |

**Note:** Non-Veg is only available on **Monday** and **Thursday**.

---

## API List for Frontend

**Base URL:** `http://127.0.0.1:8000`

### Auth

| Method | URL | Body | Description |
|---|---|---|---|
| `POST` | `/api/login/` | `{ "email", "password" }` | Login |
| `POST` | `/api/logout/` | — | Logout |

**Login response example:**
```json
{
  "message": "Login Successful",
  "employee_id": 1,
  "name": "John Doe",
  "email": "john@company.com",
  "is_admin": false
}
```

Save `employee_id` and `is_admin` after login. Send `employee_id` in the header for admin APIs.

---

### Employees

| Method | URL | Body | Description |
|---|---|---|---|
| `GET` | `/api/employees/` | — | List employees |
| `POST` | `/api/employees/` | `{ "name", "email", "password", "is_admin" }` | Add employee |
| `GET` | `/api/employees/{id}/` | — | Get one employee |
| `PUT` | `/api/employees/{id}/` | `{ "name", "email", "password", "is_admin" }` | Edit employee |
| `DELETE` | `/api/employees/{id}/` | — | Delete employee |

---

### Lunch Options

| Method | URL | Description |
|---|---|---|
| `GET` | `/api/categories/category/` | Get Veg, Non-Veg, No Lunch options |

**Response example:**
```json
[
  { "category_id": 1, "food_option": "Veg" },
  { "category_id": 2, "food_option": "No Lunch" }
]
```

Use `category_id` when applying for lunch.

---

### Lunch Application (Employee)

| Method | URL | Body | Description |
|---|---|---|---|
| `POST` | `/api/records/apply/` | `{ "employee", "application_date", "food_option", "remarks" }` | Apply for lunch |

**Example request:**
```json
{
  "employee": 1,
  "application_date": "2026-05-26",
  "food_option": 1,
  "remarks": "Optional note"
}
```

- Date format: `YYYY-MM-DD`
- Once applied for a date, it **cannot be changed**
- Duplicate apply returns `400` error

---

### Reports (Admin Only)

Send this header on every admin request:

```
X-Employee-Id: <admin_employee_id>
```

| Method | URL | Description |
|---|---|---|
| `GET` | `/api/records/today/` | Today's report |
| `GET` | `/api/records/report/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` | Date range report |
| `GET` | `/api/records/export/excel/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` | Download Excel |
| `GET` | `/api/records/export/pdf/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` | Download PDF |

For export/today, you can omit dates to use today.

**Report response example:**
```json
[
  {
    "sn": 1,
    "date": "2026-05-24",
    "employee": "John Doe",
    "remarks": "Veg"
  },
  {
    "sn": 2,
    "date": "2026-05-24",
    "employee": "Jane Smith",
    "remarks": "No Lunch"
  }
]
```

`remarks` shows the lunch choice: **Veg**, **Non-Veg**, or **No Lunch** (default if not applied).

---

## Test with Postman

1. Set base URL: `http://127.0.0.1:8000`
2. For POST requests, set header: `Content-Type: application/json`
3. Test order:
   - Create employee (admin)
   - Login with email & password
   - Get categories
   - Apply lunch
   - Get today report (add `X-Employee-Id` header with admin id)
   - Export Excel/PDF

---

## Project Structure

```
lunch_tracking_system/
├── core/           # Settings & main URLs
├── employee/       # Login, logout, employee CRUD
├── category/       # Lunch options (Veg, Non-Veg, No Lunch)
├── records/        # Apply lunch, reports, export
└── venv/
├── .dockerignore
├── docker-compose.yml
├── Dockerfile
├── manage.py
├── README.md
├── requirements.txt
└── 
```

---

## Common Errors

| Error | Fix |
|---|---|
| `Employee not found` | Check email is correct |
| `Invalid Credentials` | Wrong password |
| `Lunch already applied` | Employee already applied for that date |
| `Admin access required` | Send `X-Employee-Id` header with an admin account |
| Database connection error | Check PostgreSQL is running and `core/settings.py` is correct |
