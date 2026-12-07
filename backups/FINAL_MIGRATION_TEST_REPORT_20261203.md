# College Management System — Old Backup Migration & Full Test Report

**Date:** 2026-12-03  
**Project:** `D:\CMS`  
**Stack:** Python 3.12, Flask, MariaDB 10.4.27 (XAMPP), Jinja2, HTML5/CSS3, vanilla JS, Canvas  
**Working database:** `college_erp`  
**Status:** Migration complete, demo indicators removed, all executed tests passing

---

## 1. Backup Information

| Item | Value |
|---|---|
| Old backup file | `college_erp_before_demo_cleanup_20261201_152038.sql` |
| Old backup location | `D:\CMS\backups\college_erp_before_demo_cleanup_20261201_152038.sql` |
| Old backup size | 107,799 bytes |
| Old backup preserved | Yes — never modified or overwritten |
| Pre-migration current DB backup | `D:\CMS\backups\college_erp_before_old_backup_migration_20261203_101916.sql` (47,618 bytes) |
| Migration report (machine-readable) | `D:\CMS\backups\old_backup_migration_report_20261203_102500.json` |
| This report | `D:\CMS\backups\FINAL_MIGRATION_TEST_REPORT_20261203.md` |

### Backup verification
- The pre-migration backup was restored into a scratch database (`college_erp_backup_verify`).
- Restore exit code: `0`.
- Restored contents: 24 tables, 1 admin user, 85 activity rows, 0 domain records — exactly the pre-import state.
- The scratch database and the temporary `college_erp_old_audit` database were dropped after verification.
- The current database was never dropped or recreated.

### Source provenance (important)
The only available backup was the project's own **pre-demo-cleanup snapshot**, not an externally sourced college export. It contains the earlier Northbridge sample dataset. Its records were migrated into the live tables as normal data and its demo flags were cleared, but this report does **not** represent it as an external real-college backup.

---

## 2. Schema Comparison

| Check | Result |
|---|---|
| Tables compared | 24 |
| Tables missing in old backup | 0 |
| Tables only in old backup | 0 |
| Column differences (name/type/null/default/extra) | 0 |
| Foreign-key differences | 0 |
| Current schema changed | No |
| Data types / primary keys / unique keys | Identical |

Conclusion: the old snapshot and current `college_erp` schema were structurally identical. No destructive schema work was required.

---

## 3. Migration Summary

Import was performed in a single transaction, in dependency order, preserving original IDs. Existing real records were not overwritten. All old `is_demo` flags were written as `is_demo = 0`.

| Table | Source rows | Imported | Skipped | Failed |
|---|---:|---:|---:|---:|
| users | 18 | 17 | 1 (old admin) | 0 |
| departments | 4 | 4 | 0 | 0 |
| courses | 6 | 6 | 0 | 0 |
| subjects | 18 | 18 | 0 | 0 |
| faculty | 5 | 5 | 0 | 0 |
| students | 12 | 12 | 0 | 0 |
| enrollments | 12 | 12 | 0 | 0 |
| attendance | 176 | 176 | 0 | 0 |
| faculty_attendance | 55 | 55 | 0 | 0 |
| timetables | 36 | 36 | 0 | 0 |
| examinations | 2 | 2 | 0 | 0 |
| exam_subjects | 8 | 8 | 0 | 0 |
| results | 32 | 32 | 0 | 0 |
| fees | 12 | 12 | 0 | 0 |
| payments | 8 | 8 | 0 | 0 |
| library_books | 8 | 8 | 0 | 0 |
| book_issues | 6 | 6 | 0 | 0 |
| notices | 6 | 6 | 0 | 0 |
| events | 6 | 6 | 0 | 0 |
| complaints | 5 | 5 | 0 | 0 |
| assignments | 6 | 6 | 0 | 0 |
| faculty_subjects | 18 | 18 | 0 | 0 |
| **Total** | | **458** | | **0** |

Additional source rows intentionally not imported:

| Item | Rows | Reason |
|---|---:|---|
| Old admin user (id 1) | 1 | Current admin preserved with original hash |
| Old activity log | 217 | Historical demo/test log; not application data |
| Old system settings | 10 | Current college settings preserved |

- Duplicate records: **0**
- Failed records: **0**
- Records requiring manual review: **0**
- Current admin identity and Werkzeug password hash: **unchanged**
- Current settings: **preserved** (9 settings; no `demo_data_loaded` key)

---

## 4. Database Integrity Validation

| Validation | Result |
|---|---|
| Source vs destination counts | Match |
| Duplicate usernames / emails | 0 |
| Duplicate student IDs / faculty IDs | 0 |
| Duplicate department / course / subject codes | 0 |
| Missing student → course/department references | 0 |
| Missing faculty → department references | 0 |
| Missing subject → course references | 0 |
| Invalid timetable time ranges | 0 |
| Timetable conflicts (course / faculty / classroom) | 0 / 0 / 0 |
| Fee vs payment sum mismatches | 0 |
| `is_demo = 1` rows in all 19 flagged tables | 0 |
| Orphan / fake relationships created | None |

Final live counts: 4 departments, 6 courses, 18 subjects, 5 faculty, 12 students, 12 enrollments, 176 attendance, 55 faculty attendance, 36 timetables, 2 examinations, 8 exam subjects, 32 results, 12 fees, 8 payments, 8 library books, 6 book issues, 6 notices, 6 events, 5 complaints, 6 assignments, 18 faculty-subject links, 18 users.

---

## 5. Root Causes and Fixes

1. **Ambiguous SQL search columns (course/subject search)**
   - Symptom: `mysql.connector.errors.IntegrityError: 1052 (23000): Column 'code' in where clause is ambiguous`.
   - Cause: `_crud.py` builds `CAST({column} AS CHAR) LIKE %s`, while `courses.py` supplied unqualified `code`/`name`/`degree_type` against joined `courses c` + `departments d` and `subjects s` + `courses c`.
   - Fix: qualified search columns as `c.code`, `c.name`, `c.degree_type`, `s.code`, `s.name` in `app/modules/courses.py`.
   - Other joined CRUD configs were reviewed; their search columns were already alias-safe.

2. **CSV exports (earlier fix)**
   - Cause: export code did not consistently serialize dict rows with explicit headers/BOM.
   - Fix: explicit column serialization, `utf-8-sig` BOM, `text/csv`, proper filenames, and headers even for empty results in `app/modules/reports.py`.

3. **Timetable display/filter/check behavior (earlier fix)**
   - Cause: queries/display/filters did not consistently join subjects, faculty, courses and departments; empty-state and conflict expectations needed correction.
   - Fix: `app/modules/timetable.py` and `templates/modules/timetable/index.html`; smoke expectations updated to real conflict semantics and a non-matching academic year filter.

4. **Profile self-service authorization (earlier fix)**
   - Cause: profile update paths needed strict own-record enforcement and linked faculty/student updates.
   - Fix: `app/auth.py` updates only the signed-in user and linked person row; `app/modules/faculty.py` restricts faculty to their own profile; admin retains full access. CSRF remains enforced.

5. **Demo indicators (earlier work)**
   - Demo banner, badges, labels, demo credentials, demo CSS, demo settings card, demo routes, `DEMO_MODE`, `demo_mode` context processor, `settings.clear_demo`, and `database/seed_demo.py` were removed.
   - `database/schema.sql` no longer seeds `demo_data_loaded`.
   - `is_demo` columns were intentionally retained to avoid schema/relationship breakage; all imported rows are `0`.
   - Full scan of `app/`, `templates/`, and `static/` found **zero** demo references.

---

## 6. Module Test Results

Executed against the populated `college_erp` database.

| Module | Result | Evidence |
|---|---|---|
| Dashboard (admin/faculty/student) | PASS | Live totals: 12 active students, 5 faculty, 4 departments, 6 courses, 18 subjects, ₹2,30,000 pending, ₹3,07,000 collected; 1 upcoming exam, 5 upcoming events, 176 attendance rows. Charts and lists come from SQL queries. |
| Students | PASS | List, detail, add/edit, delete, search by student ID, department + semester filter; CSV export; 12 imported records. |
| Faculty | PASS | List, detail, edit, search by faculty ID, department filter; 5 imported records; own-profile authorization. |
| Departments | PASS | 4 imported departments; CRUD; department distributions on dashboard. |
| Courses & Subjects | PASS | 6 courses, 18 subjects; search fixed (ambiguous column); overview and filters work. |
| Attendance | PASS | 176 student attendance + 55 faculty attendance rows; reports, month/student views, percentage calculations. |
| Timetable | PASS | 36 imported slots; admin filters (course/semester/faculty/day/year); faculty schedule; student own-course view; empty state; 0 conflicts. |
| Examinations & Results | PASS | 2 exams, 8 exam subjects, 32 results; results list/detail; marksheet PDF verified (`%PDF`). |
| Fees & Payments | PASS | 12 fee rows, 8 payments; collection, pending totals, payment history; receipt PDF verified; fee CSV. |
| Library | PASS | 8 books, 6 issues; issue/return, availability, overdue views; CRUD verified. |
| Notices | PASS | 6 imported notices; publish/edit/delete workflows. |
| Events | PASS | 6 imported events; 5 upcoming; CRUD verified. |
| Complaints | PASS | 5 imported complaints; status/update/delete workflows. |
| Assignments | PASS | 6 imported assignments; CRUD, due dates, max marks verified. |
| Reports | PASS | Students, faculty, attendance, exams, fees pages; students/faculty/fees CSV verified with UTF-8 BOM, correct headers, imported IDs, and row counts; PDF receipt/marksheet verified. |
| User Management | PASS | 18 users (1 admin + 17 imported); create, edit, role assignment, activate/deactivate, reset password, delete; duplicate prevention; role guards. |
| Profiles | PASS | Admin/faculty/student profile read/update; own-record only; linked person-row phone/name sync; password change preserved; photo upload works for student/faculty and unsafe `.txt` is rejected. |
| Settings | PASS (scope noted) | College profile, academic year, semester, currency and related settings save correctly. Backup/Restore and notification settings are **not present** in the existing Settings UI; no fake feature was added. |

### Existing-schema scope notes
The schema intentionally has no `assignment_submissions`, `event_registrations`, `academic_years`, `semesters`, or `classrooms` tables. Semester/classroom are columns; assignment marks are stored on the assignment; event registration and submission workflows do not exist in this project. No fake relationships or tables were created.

---

## 7. Security Verification

| Requirement | Result |
|---|---|
| Werkzeug password hashing retained | PASS — old hashes imported unchanged; no plaintext passwords |
| Session authentication | PASS — all three roles logged in and out successfully |
| Role-based authorization | PASS — student blocked from students/faculty/settings; faculty blocked from settings and other faculty profiles; admin allowed |
| CSRF protection | PASS — profile POST without token returns 400; all tested forms use tokens |
| Parameterized SQL | PASS — no string-interpolated user input in queries touched |
| Upload validation | PASS — photo upload accepted for png/jpg/jpeg/gif; `.txt` rejected with error |
| File upload safety | PASS — randomized names, restricted extensions, upload folder |
| Error handling / transactions | PASS — imports and multi-row profile updates use transactions/rollback |
| Password/hash exposure in UI | None observed |
| Existing real records overwritten | None — pre-import domain tables were empty; admin preserved |

---

## 8. Test Execution Results

| Test | Command | Result |
|---|---|---|
| Python compilation | `& 'D:\CMS\.venv\Scripts\python.exe' -m compileall D:\CMS\app D:\CMS\tests D:\CMS\run.py` | PASS |
| Full smoke suite | `& 'D:\CMS\.venv\Scripts\python.exe' tests\smoke_test.py` | **PASS — 881 checks**, admin/faculty/student |
| Imported-data audit | `cms_imported_data_checks.py` (temporary) | **PASS — 159 checks** |
| Dashboard audit | `cms_dashboard_check.py` (temporary) | PASS — live figures for all roles |
| Photo upload audit | `cms_photo_upload_check.py` (temporary) | PASS — upload + unsafe-type rejection |
| Backup restore audit | Scratch DB restore of pre-migration dump | PASS — 24 tables, admin, 85 activities, 0 domain rows |
| Demo scan | `app/`, `templates/`, `static/` scanned for `demo` | PASS — zero UI/code demo references |
| Remaining demo flags | SQL count `WHERE is_demo=1` across 19 tables | PASS — all 0 |
| Test activity cleanup | Removed smoke/audit-generated activity rows | PASS — only admin sign-in/out history remains |

---

## 9. Files Modified

### Migration/verification code (this session)
- `app/modules/courses.py` — alias-qualified course/subject search columns
- `tests/smoke_test.py` — real timetable-conflict and empty-state assertions

### Earlier migration hardening / demo removal
- `app/config.py`
- `app/__init__.py`
- `app/auth.py`
- `app/utils.py`
- `app/modules/settings.py`
- `app/modules/faculty.py`
- `app/modules/reports.py`
- `app/modules/timetable.py`
- `templates/base.html`
- `templates/auth/login.html`
- `templates/auth/profile.html`
- `templates/modules/list.html`
- `templates/modules/timetable/index.html`
- `templates/modules/timetable/faculty.html`
- `templates/modules/faculty/profile.html`
- `templates/modules/faculty/list.html`
- `templates/modules/students/profile.html`
- `templates/modules/students/list.html`
- `templates/modules/settings/users.html`
- `templates/modules/settings/index.html`
- `static/css/app.css`
- `database/schema.sql`
- `database/seed_demo.py` — removed
- Demo route/module and demo CSS/credential artifacts — removed

No Git repository is present, so these are recorded from the work completed rather than a commit diff.

---

## 10. Exact Run Commands

### Start MariaDB (XAMPP), if not already running
```powershell
& 'C:\xampp\mysql\bin\mysqld.exe' --defaults-file='C:\xampp\mysql\bin\my.ini' --standalone
```

### Run the website
```powershell
cd D:\CMS
& 'D:\CMS\.venv\Scripts\python.exe' run.py
```
Open: `http://127.0.0.1:5000`

### Optional production-like run (disables Flask debugger)
```powershell
cd D:\CMS
$env:CMS_DEBUG='0'
& 'D:\CMS\.venv\Scripts\python.exe' run.py
```

### Re-run tests
```powershell
& 'D:\CMS\.venv\Scripts\python.exe' -m compileall D:\CMS\app D:\CMS\tests D:\CMS\run.py
& 'D:\CMS\.venv\Scripts\python.exe' tests\smoke_test.py
```

### Create a new backup
```powershell
& 'C:\xampp\mysql\bin\mysqldump.exe' -u root --single-transaction --routines --triggers --result-file="D:\CMS\backups\college_erp_$(Get-Date -Format 'yyyyMMdd_HHmmss').sql" college_erp
```

### Local login accounts
| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `Admin@123` |
| Faculty | `faculty1` | `Faculty@123` |
| Student | `student1` | `Student@123` |

Change these before any public deployment.

---

## 11. Final Status

- **Database integrity:** PASS — counts match, no duplicates, no orphans, no conflicts, no fee/payment mismatches.
- **Login functionality:** PASS — admin, faculty and student accounts authenticate.
- **Role-based permissions:** PASS — admin/faculty/student boundaries enforced.
- **CSV exports:** PASS — UTF-8 BOM, correct headers/filenames, imported rows and special characters preserved.
- **PDF exports:** PASS — fee receipt and marksheet PDFs generated from imported records.
- **Demo indicator removal:** PASS — no demo banner/icon/badge/label/message/route/credential/config remains in the UI or code; all `is_demo` flags are 0.
- **Website functionality:** PASS — all implemented modules load and operate with imported records.
- **Smoke test:** **PASS — 881 checks**.
- **Imported-data audit:** **PASS — 159 checks**.
- **Compilation:** PASS.

The site is ready for a professional local showcase using the migrated records. Disclosed gaps: no backup/restore or notification-settings UI, no event-registration or assignment-submission tables/workflows in the existing project; these were not fabricated.
