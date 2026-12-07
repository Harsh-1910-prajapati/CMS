# College Management System (CMS ERP)

A complete, self-contained college administration portal built with **HTML5 / CSS3 / vanilla JavaScript**, **Python 3 + Flask**, and **MySQL / MariaDB**. It includes role-based dashboards for administrators, faculty members and students, plus working pages for every item in the sidebar.

No frontend framework, CSS framework, Node.js, PHP, Firebase or MongoDB is used. Charts are drawn with the native HTML Canvas API and PDF documents are generated with ReportLab.

The application runs in normal production-style mode: there is no demo banner, demo login panel, demo seeder or demo-data control.

---

## 1. Features

- **Secure authentication** — hashed passwords, custom session handling, CSRF protection on every state-changing request, role-based access control.
- **Admin dashboard** — live MySQL statistics, student distribution chart, attendance trend, fee collection chart, recent activity, upcoming events, latest registrations and announcements.
- **Students** — admissions, profiles, search/filter, pagination, document photo upload, enrollment history, status toggle and profile edits.
- **Faculty** — directory, profiles, subject allocation, schedules and faculty attendance.
- **Departments / Courses & Subjects** — full CRUD with unique codes, filters and validation.
- **Attendance** — subject-wise student attendance marking, faculty attendance, monthly reports, low-attendance alerts and student history.
- **Examinations** — exam creation, subject schedules, marks entry, grade calculation, results and downloadable PDF mark sheets.
- **Fees & Payments** — fee creation/bulk generation, cash/UPI/bank transfer payments, balance tracking, payment history and PDF receipts.
- **Timetable** — complete weekly slot list and grid with course, semester, faculty, day and classroom filters plus clash detection.
- **Notices / Events** — notices with audience targeting and attachments, event calendar and upcoming-event lists.
- **Library** — book catalogue, issue/return with due dates and late fines.
- **Complaints** — student submissions with admin responses and status workflow.
- **Assignments** — faculty publishing and course/semester-scoped student views.
- **Reports** — student, faculty, attendance, fee and examination reports with charts plus Excel-compatible CSV exports (UTF-8 with BOM).
- **Settings** — college profile, academic year and user/role administration with password resets.
- **Profiles** — every user can view and update only their own account details and password; faculty/student records stay in sync.

---

## 2. Technology stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, vanilla JavaScript, Canvas API |
| Backend | Python 3.10+, Flask 3 |
| Database | MySQL 5.7+ / MariaDB 10.4+ |
| MySQL driver | `mysql-connector-python` |
| PDF | `reportlab` |
| Server | Flask development server (WSGI-compatible app factory) |

---

## 3. Installation

### 3.1 Prerequisites

- Python 3.10 or newer
- MySQL or MariaDB running locally (XAMPP works)
- A MySQL user with permission to create a database (default configuration uses `root` with an empty password on `127.0.0.1:3306`)

### 3.2 Create a virtual environment

Open a terminal in `D:\CMS` and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3.3 Create the database and tables

The schema creates `college_erp`, all tables, keys, indexes and default settings:

```powershell
C:\xampp\mysql\bin\mysql.exe -u root < database\schema.sql
```

If your MySQL installation requires a password:

```powershell
C:\xampp\mysql\bin\mysql.exe -u root -p < database\schema.sql
```

### 3.4 Create the first administrator

After applying the schema, create an administrator account from the MySQL prompt:

```sql
USE college_erp;
INSERT INTO users (username, email, password_hash, role, full_name, must_change_password)
VALUES ('admin', 'admin@example.edu', '<werkzeug-password-hash>', 'admin', 'Administrator', 1);
```

Generate the hash with the project virtual environment:

```powershell
.\.venv\Scripts\python.exe -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('ChooseAStrongPassword'))"
```

Additional administrators, faculty and students are created from **Settings → Manage users**, **Faculty → Add** and **Students → Add**. Accounts created through the interface require a password change at first login.

### 3.5 Run the application

```powershell
.\.venv\Scripts\python.exe run.py
```

Open **http://127.0.0.1:5000** in your browser.

---

## 4. Configuration

Configuration is read from environment variables so no source edits are needed:

| Variable | Default | Purpose |
|---|---|---|
| `CMS_SECRET_KEY` | development key | Flask session signing key — **set this in production** |
| `CMS_DB_HOST` | `127.0.0.1` | MySQL host |
| `CMS_DB_PORT` | `3306` | MySQL port |
| `CMS_DB_USER` | `root` | MySQL user |
| `CMS_DB_PASSWORD` | empty | MySQL password |
| `CMS_DB_NAME` | `college_erp` | Database name |
| `CMS_PORT` | `5000` | Flask port |
| `CMS_DEBUG` | `1` | Debug mode (`0` disables it) |

Example (PowerShell):

```powershell
$env:CMS_SECRET_KEY = "replace-with-a-long-random-value"
$env:CMS_DB_PASSWORD = "your-mysql-password"
.\.venv\Scripts\python.exe run.py
```

Check the health endpoint at `http://127.0.0.1:5000/health` — it returns `{"status":"ok","database":"connected"}` when MySQL is reachable.

---

## 5. Project structure

```text
D:\CMS
├── app/
│   ├── __init__.py               # App factory, navigation, CSRF, error handlers
│   ├── config.py                # Environment-based configuration
│   ├── db.py                    # Connection pool, query helpers, pagination, transactions
│   ├── auth.py                  # Login, logout, profile, password change
│   ├── decorators.py            # Role-based access control
│   ├── utils.py                 # Validation, IDs, uploads, grades, filters, activity log
│   ├── modules/                 # One blueprint per feature module
│   │   ├── _crud.py             # Generic secure CRUD builder
│   │   └── dashboard.py, students.py, faculty.py, attendance.py, ...
│   └── services/pdf.py          # Receipt and mark sheet PDF generation
├── database/
│   └── schema.sql               # Complete MySQL schema
├── static/
│   ├── css/app.css              # Complete responsive theme
│   └── js/app.js, charts.js     # UI behaviour and native Canvas charts
├── templates/                   # Shared layout, dashboards and module pages
├── tests/
│   └── smoke_test.py            # Self-contained end-to-end smoke test
├── requirements.txt
├── run.py
└── README.md
```

---

## 6. Security notes

- Passwords are stored as salted hashes using `werkzeug.security`.
- All POST requests require a per-session CSRF token embedded in forms.
- Access to each route is checked against the logged-in user's role; students can only see their own fees, results, complaints and attendance.
- Faculty members can open only their own faculty profile; administrators can open any profile.
- Profile routes contain no record ID, so a signed-in user cannot edit somebody else's account.
- SQL parameters are always passed through `mysql-connector-python` placeholders; dynamic identifiers come only from fixed internal configuration.
- Uploaded files are renamed with a random token and validated by extension.
- Set a strong `CMS_SECRET_KEY`, disable `CMS_DEBUG`, and use a proper WSGI server plus HTTPS before any production deployment.

---

## 7. Troubleshooting

| Problem | Fix |
|---|---|
| `2003 Can't connect to MySQL server` | Start MySQL/MariaDB (e.g. XAMPP Control Panel) and confirm host/port/credentials. |
| `1049 Unknown database 'college_erp'` | Re-run `database/schema.sql`. |
| Login page shows CSRF error | Reload the page; sessions expire after 8 hours. |
| Empty charts | Enter records through the application — charts render directly from MySQL data. |
| Uploaded attachment missing | Check that `static/uploads/` is writable and files are under 8 MB. |
| Port 5000 already in use | Run with `$env:CMS_PORT = "5001"`. |

---

## 8. Smoke test

The smoke test creates its own temporary real (`is_demo = 0`) fixtures, exercises all three roles, PDF/CSV downloads, CSRF and role checks, the main create/edit/delete workflows, then removes every fixture it created.

Prerequisites: MySQL running, `database/schema.sql` applied, and one real administrator account (`admin` / `Admin@123` by default in a fresh local install).

```powershell
.\.venv\Scripts\python.exe -m compileall .
.\.venv\Scripts\python.exe tests\smoke_test.py
```

It prints `SMOKE TEST PASSED: <count> checks across admin, faculty and student roles` on success.
#   C M S  
 