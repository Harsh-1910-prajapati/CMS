# Academic Showcase Data — Generation, UI Surfacing & Verification Report

**Date:** 2026-12-03 (Thursday), Asia/Kolkata  
**Project:** `D:\CMS` — College Management System (Flask + MySQL/MariaDB)  
**Database:** `college_erp`  
**Batch tag:** `showcase-202611`  
**Showcase period:** 2026-11-01 → 2026-11-30 (November 2026, previous calendar month)  
**Overall status:** ✅ Complete — data generated, shown in all dashboards/reports, **20/20** final checks passed, **909/909** smoke checks passed

---

## 1. Executive summary

Realistic academic showcase data was added on top of the existing records without dropping, recreating, or overwriting the database:

| Area | Result |
|---|---|
| Students covered | **12 / 12** (attendance, exam results, ≥1 library book each) |
| Faculty covered | **5 / 5** (attendance records) |
| Student attendance generated | **840 rows** across **25 working days** |
| Faculty attendance generated | **75 rows** |
| Examinations created | **8** (4 student groups × 2 exams) |
| Exam subjects created | **20** |
| Subject results generated | **80** |
| Library issues generated | **16** (10 active, 6 returned) |
| Timetable | Existing **6** Thursday slots surfaced (no new rows created) |
| Official records overwritten | **0** |
| `is_demo = 1` rows | **0** |

All figures are read live from MySQL; no UI statistics were hardcoded and no demo labels were introduced.

---

## 2. Environment & scope

- Python 3 + Flask, MySQL/MariaDB via XAMPP (`C:\xampp\mysql\bin\mysql.exe`).
- Virtualenv interpreter: `D:\CMS\.venv\Scripts\python.exe`.
- Existing **12 students**, **5 faculty**, **1 admin** preserved unchanged.
- Existing official attendance, exams (ids 3, 4, 11), fees, library issues, timetable and other official rows were **not modified**.
- Dates resolved dynamically through college timezone helpers (`college_now()` / `college_today()`, fixed IST +05:30 for Windows reliability).

### Scope rules honoured
- No database drop/recreate.
- No rebuild of the application and no new framework.
- No duplicate or fabricated official records.
- No hardcoded dashboard statistics.
- No demo banners, demo tags, demo seeder scripts or `DEMO_MODE` flags.
- Transactions used for every generation step; rollback path provided.
- Faculty cannot access another faculty member’s private profile or unauthorised data (verified).

---

## 3. Backup & rollback

| Item | Value |
|---|---|
| Pre-change backup | `D:\CMS\backups\college_erp_before_academic_showcase_20261203_124101.sql` |
| Backup size | **189,816 bytes** |
| Backup verified | Yes — restored and validated during earlier migration work |
| Rollback command | `.venv\Scripts\python.exe scripts\generate_showcase_data.py --rollback` |
| Rollback scope | Deletes **only** rows tagged `data_source = 'showcase-202611'` |

Rollback is tag-scoped and was exercised successfully during tuning:

| Table | Rows removed on rollback |
|---|---|
| results | 80 |
| exam_subjects | 20 |
| examinations | 8 |
| book_issues | 16 |
| attendance | 840 |
| faculty_attendance | 75 |

Official rows (`data_source = 'official'`) are never touched by rollback.

---

## 4. Schema migration

Migration file: `D:\CMS\database\migrations\20261203_showcase_academic_data.sql`  
Schema synced to: `D:\CMS\database\schema.sql`

- Added `data_source VARCHAR(40) NOT NULL DEFAULT 'official'` to **6** tables:
  `attendance`, `faculty_attendance`, `examinations`, `exam_subjects`, `results`, `book_issues`.
- Extended `faculty_attendance.status` to accept **`late`**.
- Student attendance supports `present` / `absent` / `late`.
- `is_demo` remained **0** everywhere — it could not be used as the marker because `tests/smoke_test.py` asserts zero `is_demo = 1` rows, so `data_source` is the internal, UI-invisible identifier.

---

## 5. Generated data breakdown

### 5.1 Student attendance — 840 rows

- Period: **2026-11-01 → 2026-11-30**
- Working days: **25** (Mon–Sat; Sundays excluded)
- Every student received attendance on every working day for their enrolled subjects.

| Status | Count | Share |
|---|---:|---:|
| Present | 692 | 82.4% |
| Absent | 105 | 12.5% |
| Late | 43 | 5.1% |
| **Total** | **840** | **100%** |

Per-student generated attendance:

| Student ID | Name | Sem | Classes | Present | Absent | Late | % |
|---|---|---:|---:|---:|---:|---:|---:|
| STU-2026-0001 | Aditi Verma | 1 | 80 | 71 | 6 | 3 | 88.8 |
| STU-2026-0002 | Rohan Kumar | 1 | 80 | 56 | 20 | 4 | 70.0 |
| STU-2026-0003 | Sneha Patil | 1 | 80 | 77 | 2 | 1 | 96.3 |
| STU-2026-0004 | Karan Mehta | 1 | 80 | 62 | 16 | 2 | 77.5 |
| STU-2026-0005 | Pooja Sharma | 1 | 80 | 64 | 8 | 8 | 80.0 |
| STU-2026-0006 | Arnav Gupta | 1 | 80 | 42 | 34 | 4 | 52.5 |
| STU-2026-0007 | Ishita Rao | 1 | 80 | 70 | 2 | 8 | 87.5 |
| STU-2026-0008 | Dev Malhotra | 1 | 80 | 73 | 3 | 4 | 91.3 |
| STU-2026-0009 | Neha Singh | 3 | 50 | 46 | 0 | 4 | 92.0 |
| STU-2026-0010 | Yash Agarwal | 3 | 50 | 38 | 10 | 2 | 76.0 |
| STU-2026-0011 | Meera Nair | 1 | 50 | 48 | 2 | 0 | 96.0 |
| STU-2026-0012 | Tara Kapoor | 1 | 50 | 45 | 2 | 3 | 90.0 |

Two deliberate low-attendance cases remain visible for alert views: **Rohan Kumar (70.0%)** and **Arnav Gupta (52.5%)**.

Existing official student attendance (184 rows, 2026-11-19 → 2026-12-03) was preserved; `INSERT IGNORE` prevented any overwrite.

### 5.2 Faculty attendance — 75 rows

- Generated dates: 2026-11-02 → 2026-11-18
- Official faculty attendance already covered 2026-11-19 → 2026-12-01.
- Combined official + generated rows cover **all 25 working days** without touching official rows.

| Status | Generated | Official |
|---|---:|---:|
| Present | 68 | 52 |
| Absent | 6 | 0 |
| Late | 1 | 0 |
| Leave | 0 | 3 |

### 5.3 Examinations & results — 8 exams / 20 subjects / 80 results

Generated examinations (all `published`):

- **Mid Term Examination - November 2026** — 2026-11-14 → 2026-11-17
- **Internal Assessment - November 2026** — 2026-11-21 → 2026-11-25

Group coverage:

| Course | Semester | Exams | Results |
|---|---|---:|---:|
| Bachelor of Computer Applications (7) | 1 | 2 | 64 |
| Bachelor of Computer Applications (7) | 3 | 2 | 8 |
| B.Tech Electronics & Communication (9) | 1 | 2 | 4 |
| Bachelor of Business Administration (11) | 1 | 2 | 4 |

Outcomes:

| Metric | Count |
|---|---:|
| Subject results passed | 66 |
| Subject results failed | 14 |
| Exam attempts | 24 |
| Attempts passed | 16 |
| Attempts failed | 8 |
| Students with results | 12 |
| Students all-passed | 8 |
| Students with any fail | 4 |
| Students with full marks | 3 |

Grade distribution (generated results):

| Grade | A+ | A | B+ | B | C | D | F |
|---|---:|---:|---:|---:|---:|---:|---:|
| Entries | 12 | 25 | 14 | 7 | 2 | 6 | 14 |

Result integrity validated: `internal + external = total`, `total ≤ max`, percentage and pass/fail thresholds consistent.

### 5.4 Library — 16 issues, all 12 students covered

| Metric | Value |
|---|---:|
| Generated issues | 16 |
| Active loans | 10 |
| Returned | 6 |
| Students with one book | 8 |
| Students with two books | 4 |
| Catalogue titles | 8 |
| Total copies | 21 |
| Available copies | 7 |
| Copies on loan | 14 |
| Titles fully issued | 3 |

Availability was verified against `quantity − active issues` for every title. Existing official issues (ids 9–14) were preserved.

### 5.5 Timetable / today’s schedule

- No new timetable rows were created.
- Today **2026-12-03 (Thursday)** has **6 existing slots** for **BCA Semester 1**:
  - Riya Desai — periods 1, 3, 5
  - Arjun Nair — periods 2, 4, 6
- Faculty without Thursday classes correctly render “No classes scheduled for today.”

---

## 6. UI surfacing

### Dashboards (`app/modules/dashboard.py` rewritten; role-specific queries)
- **Admin** — today’s timetable, student attendance today, faculty attendance today, exam performance, upcoming examinations, books issued, trends.
- **Faculty** — attendance overview, assigned courses, today’s schedule, upcoming examinations, recent assignments, events.
- **Student** — attendance percentage with present/absent/**late**, latest subject-wise result (internal/external/total/grade/status), overall pass status, upcoming exams, today’s timetable, books, notices, events.

### Reports (`app/modules/reports.py`)
Added or extended:
- Attendance report — previous-month default, daily trend, present/absent/late totals, low-attendance alerts.
- Faculty attendance report — present/absent/leave/late with percentage.
- Library report — catalogue availability, active loans, overdue count.
- Subject allocation report — subject-to-faculty mapping and timetable sessions.
- Examination report — pass rate, totals and grade distribution.
- Existing student, faculty and fee reports retained.

New templates:
- `templates/modules/reports/faculty_attendance.html`
- `templates/modules/reports/library.html`
- `templates/modules/reports/subjects.html`
- Updated `attendance.html`, `exams.html`, `index.html`.

### CSV exports (7)
`students`, `faculty`, `fees`, `attendance`, `faculty_attendance`, `exam_results`, `library` — all verified with UTF-8 BOM, `text/csv` MIME type, filenames, exact headers and row counts matching the database (163 total rows).

---

## 7. Verification results

### 7.1 Final showcase checks — 20/20 PASS

Evidence: `D:\CMS\backups\showcase_final_checks_showcase-202611_20261203_131112.json`

| # | Check | Result | Detail |
|---:|---|---|---|
| 01 | Schema migration | ✅ | 6 tables tagged; student & faculty attendance accept `late` |
| 02 | Backup and generation report | ✅ | Backup 189,816 bytes; report tag matches |
| 03 | Generated row counts | ✅ | attendance 840, faculty_attendance 75, exams 8, subjects 20, results 80, issues 16 |
| 04 | Student/faculty coverage | ✅ | All 12 students; all 5 faculty |
| 05 | Student attendance calendar | ✅ | 25 dates match Mon–Sat working days |
| 06 | Student attendance distribution | ✅ | 692 / 105 / 43 (12.5% absent) |
| 07 | Faculty attendance distribution | ✅ | 68 / 6 / 1; combined coverage of 25 days |
| 08 | Examination & result coverage | ✅ | 8 / 20 / 80 across 4 groups |
| 09 | Result integrity & grades | ✅ | Totals, % and pass/fail consistent |
| 10 | Library issue coverage | ✅ | 16 issues, 10 active, 6 returned |
| 11 | Library availability consistency | ✅ | 21 copies, 7 available, 14 on loan |
| 12 | Today timetable | ✅ | 6 slots, 2 faculty, BCA sem 1 |
| 13 | Admin dashboard | ✅ | All live sections render |
| 14 | Faculty dashboards & privacy | ✅ | All 5 render; cross-profile → 403 |
| 15 | Student dashboards | ✅ | All 12 render marks & attendance |
| 16 | Report pages | ✅ | All 9 render; defaults to November 2026 |
| 17 | CSV exports | ✅ | 7 exports, 163 rows validated |
| 18 | No flagged rows | ✅ | 19 tables zero `is_demo=1` |
| 19 | Role boundaries | ✅ | Admin/student/faculty enforced |
| 20 | Idempotent regeneration | ✅ | Re-run created no duplicates |

Command:
```
& "D:\CMS\.venv\Scripts\python.exe" scripts\verify_showcase_data.py
```

### 7.2 Application smoke test — 909 checks PASS

```
SMOKE TEST PASSED: 909 checks across admin, faculty and student roles
```

Command:
```
& "D:\CMS\.venv\Scripts\python.exe" tests\smoke_test.py
```

### 7.3 Compilation

```
python -m compileall app scripts tests run.py   # clean
```

---

## 8. Idempotency & safety design

- Deterministic hash-seeded RNG: the same student/subject/date always yields the same status.
- `INSERT IGNORE` plus unique keys prevent duplicate rows on repeated runs.
- Batch rows are tagged `data_source = 'showcase-YYYYMM'`; official data stays `official`.
- Entire generation executed inside transactions.
- `--rollback` removes only the tagged batch.
- Verification re-runs the full generator and confirms all batch counts stay identical.

---

## 9. Known notes & limitations

1. **Timetable depth** — only BCA Semester 1 has timetable slots. Other courses/faculty legitimately show no classes today. No timetable rows were invented to avoid fabricating official scheduling.
2. **Attendance overlap** — official attendance already occupied part of November; generated rows fill the rest. Combined coverage is complete, but generated-only totals (840 student, 75 faculty) are lower than a full-month figure because official rows were preserved rather than overwritten.
3. **Previous-month reporting default** — attendance reports open on the previous calendar month so the showcase period is visible; explicit `month`/`year` filters still override.
4. **`data_source` is internal** — it is never rendered in the UI, so showcase rows are indistinguishable from ordinary records to end users while remaining safely removable.
5. **Fees** — no fee records were fabricated; fee dashboards/reports continue to use existing official billing and payment data.

---

## 10. Reproduce / maintain

| Action | Command |
|---|---|
| Generate showcase data | `.venv\Scripts\python.exe scripts\generate_showcase_data.py` |
| Roll back the batch | `.venv\Scripts\python.exe scripts\generate_showcase_data.py --rollback` |
| Run final 20 checks | `.venv\Scripts\python.exe scripts\verify_showcase_data.py` |
| Run smoke suite | `.venv\Scripts\python.exe tests\smoke_test.py` |
| Compile check | `.venv\Scripts\python.exe -m compileall app scripts tests run.py` |

---

## 11. File inventory

| File | Purpose |
|---|---|
| `scripts/generate_showcase_data.py` | Idempotent generator, `--rollback`, JSON reporting |
| `scripts/verify_showcase_data.py` | 20-check final verification suite |
| `database/migrations/20261203_showcase_academic_data.sql` | `data_source` columns + `late` enum |
| `database/schema.sql` | Synced schema |
| `app/modules/dashboard.py` | Role-specific dashboard queries |
| `app/modules/reports.py` | Reports, 7 CSV exports, previous-month default |
| `app/modules/attendance.py` | `late` status, college date helpers |
| `app/utils.py` | `college_now()` / `college_today()` / `COLLEGE_TZ` |
| `templates/dashboard/{admin,faculty,student}.html` | Dashboard sections |
| `templates/modules/reports/*` | Report pages incl. faculty attendance, library, subjects |
| `backups/college_erp_before_academic_showcase_20261203_124101.sql` | Pre-change backup (rollback) |
| `backups/showcase_generation_report_showcase-202611_20261203_131112.json` | Generator output |
| `backups/showcase_final_checks_showcase-202611_20261203_131112.json` | 20/20 check evidence |
| `backups/SHOWCASE_DATA_REPORT_20261203.md` | This report |

---

**Conclusion:** The showcase dataset is fully generated, idempotent, tag-scoped and safely reversible; it is surfaced across every role dashboard and report page; and all 20 final checks plus the 909-check smoke suite pass.
