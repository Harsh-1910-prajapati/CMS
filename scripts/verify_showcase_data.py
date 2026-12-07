#!/usr/bin/env python3
"""Run the final 20 showcase-data checks against the live database and app.

The script combines direct MySQL integrity checks with Flask test-client checks
for dashboards, reports and role boundaries. It is read-only except for the
final idempotency re-run of the generator, which inserts nothing when the same
batch already exists. Results are printed and saved as JSON in ``backups``.

Run with:
    .venv\\Scripts\\python.exe scripts\\verify_showcase_data.py
"""
import calendar
import csv
import io
import json
import os
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import mysql.connector  # noqa: E402

from app import create_app  # noqa: E402
from app.config import Config  # noqa: E402
from app.utils import college_now, college_today  # noqa: E402

BACKUP_DIR = Path(BASE_DIR) / 'backups'
GENERATOR = Path(BASE_DIR) / 'scripts' / 'generate_showcase_data.py'
ISSUE_TABLES = [
    'users', 'students', 'faculty', 'departments', 'courses', 'subjects',
    'attendance', 'faculty_attendance', 'examinations', 'results', 'fees',
    'payments', 'timetables', 'notices', 'events', 'library_books',
    'book_issues', 'complaints', 'assignments',
]
CSV_HEADERS = {
    'students': ['Student ID', 'Name', 'Email', 'Phone', 'Department',
                 'Course', 'Semester', 'Status'],
    'faculty': ['Faculty ID', 'Name', 'Email', 'Phone', 'Department',
                'Designation', 'Qualification'],
    'fees': ['Receipt', 'Student ID', 'Name', 'Semester', 'Amount',
             'Method', 'Date'],
    'attendance': ['Student ID', 'Name', 'Course', 'Semester', 'Classes',
                   'Present', 'Absent', 'Late', 'Percentage'],
    'faculty_attendance': ['Faculty ID', 'Name', 'Department', 'Classes',
                           'Present', 'Absent', 'Leave', 'Late', 'Percentage'],
    'exam_results': ['Student ID', 'Name', 'Examination', 'Exam Type',
                     'Subject Code', 'Subject', 'Internal', 'External', 'Total',
                     'Maximum', 'Percentage', 'Grade', 'Status', 'Published'],
    'library': ['Title', 'Author', 'Category', 'Copies', 'Available',
                'Issued', 'Shelf'],
}

TODAY = college_today()
FIRST_THIS_MONTH = TODAY.replace(day=1)
PREV_LAST = FIRST_THIS_MONTH - timedelta(days=1)
PREV_FIRST = PREV_LAST.replace(day=1)
TAG = f'showcase-{PREV_FIRST:%Y%m}'
PERIOD_LABEL = f'{calendar.month_name[PREV_FIRST.month]} {PREV_FIRST.year}'
CHECK_RESULTS = []


def working_days(first, last):
    days = []
    current = first
    while current <= last:
        if current.weekday() != 6:
            days.append(current)
        current += timedelta(days=1)
    return days


WORKING_DAYS = working_days(PREV_FIRST, PREV_LAST)


class Db:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host=Config.MYSQL_HOST, port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER, password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE, charset=Config.MYSQL_CHARSET)

    def all(self, sql, params=()):
        cursor = self.conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, params)
            return cursor.fetchall()
        finally:
            cursor.close()

    def one(self, sql, params=()):
        rows = self.all(sql, params)
        return rows[0] if rows else None

    def close(self):
        self.conn.close()


DB = Db()
APP = create_app()
APP.config['TESTING'] = True


def status_check(name, func):
    try:
        detail = func()
        CHECK_RESULTS.append({'name': name, 'status': 'PASS', 'detail': detail})
        print(f'PASS  {name}')
        print(f'      {detail}')
    except Exception as exc:  # noqa: BLE001 - the checker reports every failure
        CHECK_RESULTS.append({'name': name, 'status': 'FAIL', 'detail': str(exc)})
        print(f'FAIL  {name}')
        print(f'      {exc}')


def client_for(user_id):
    client = APP.test_client()
    with client.session_transaction() as session:
        session['user_id'] = user_id
    return client


def get_html(client, path):
    response = client.get(path)
    return response, response.data.decode('utf-8', 'ignore')


def load_people():
    students = DB.all(
        'SELECT s.id, s.student_id, s.first_name, s.last_name, s.user_id, '
        's.course_id, s.semester, u.username FROM students s '
        'JOIN users u ON u.id = s.user_id WHERE s.status = %s ORDER BY s.id',
        ('active',))
    faculty = DB.all(
        'SELECT f.id, f.faculty_id, f.first_name, f.last_name, f.user_id, '
        'u.username FROM faculty f JOIN users u ON u.id = f.user_id '
        'WHERE f.status = %s ORDER BY f.id', ('active',))
    return students, faculty


STUDENTS, FACULTY = load_people()
ADMIN = DB.one("SELECT id FROM users WHERE role='admin' AND status='active' ORDER BY id LIMIT 1")
ADMIN_CLIENT = client_for(ADMIN['id']) if ADMIN else None


def check_01_schema():
    rows = DB.all(
        "SELECT TABLE_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() "
        "AND COLUMN_NAME = 'data_source' ORDER BY TABLE_NAME")
    found = {row['TABLE_NAME'] for row in rows}
    expected = {'attendance', 'faculty_attendance', 'examinations', 'exam_subjects',
                'results', 'book_issues'}
    assert found == expected, f'data_source tables are {sorted(found)}'
    faculty_status = DB.one(
        "SELECT COLUMN_TYPE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() "
        "AND TABLE_NAME = 'faculty_attendance' AND COLUMN_NAME = 'status'")['COLUMN_TYPE']
    student_status = DB.one(
        "SELECT COLUMN_TYPE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() "
        "AND TABLE_NAME = 'attendance' AND COLUMN_NAME = 'status'")['COLUMN_TYPE']
    assert 'late' in faculty_status and 'late' in student_status
    return '6 generated-data tables tagged; student and faculty attendance accept late.'


def check_02_backup_and_report():
    backup = BACKUP_DIR / 'college_erp_before_academic_showcase_20261203_124101.sql'
    assert backup.exists(), f'backup missing: {backup}'
    assert backup.stat().st_size > 100000, 'backup is unexpectedly small'
    reports = sorted(BACKUP_DIR.glob('showcase_generation_report_*.json'),
                     key=lambda path: path.stat().st_mtime)
    assert reports, 'no generator report found'
    latest = reports[-1]
    report = json.loads(latest.read_text(encoding='utf-8'))
    assert report['batch_tag'] == TAG, f"report tag {report['batch_tag']} != {TAG}"
    assert report['previous_month']['first'] == PREV_FIRST.isoformat()
    assert report['previous_month']['last'] == PREV_LAST.isoformat()
    return f'{backup.name} ({backup.stat().st_size} bytes); latest report {latest.name}.'


def check_03_generated_counts():
    expected = {
        'attendance': 840, 'faculty_attendance': 75, 'examinations': 8,
        'exam_subjects': 20, 'results': 80, 'book_issues': 16,
    }
    found = {table: DB.one(f'SELECT COUNT(*) AS n FROM {table} WHERE data_source=%s',
                           (TAG,))['n'] for table in expected}
    assert found == expected, f'generated counts {found}'
    return 'Generated rows: ' + ', '.join(f'{table}={count}' for table, count in found.items()) + '.'


def check_04_coverage():
    for student in STUDENTS:
        counts = {
            'attendance': DB.one('SELECT COUNT(*) AS n FROM attendance WHERE student_id=%s',
                                 (student['id'],))['n'],
            'results': DB.one('SELECT COUNT(*) AS n FROM results WHERE student_id=%s',
                              (student['id'],))['n'],
            'issues': DB.one('SELECT COUNT(*) AS n FROM book_issues WHERE student_id=%s '
                             'AND data_source=%s', (student['id'], TAG))['n'],
        }
        assert all(int(value) > 0 for value in counts.values()), \
            f"{student['student_id']} coverage {counts}"
    for member in FACULTY:
        count = DB.one('SELECT COUNT(*) AS n FROM faculty_attendance WHERE faculty_id=%s',
                       (member['id'],))['n']
        assert int(count) > 0, f"{member['faculty_id']} has no faculty attendance"
    return f'All {len(STUDENTS)} students have attendance, results and library issues; all {len(FACULTY)} faculty have attendance.'


def check_05_student_calendar():
    rows = DB.all(
        'SELECT DISTINCT class_date, WEEKDAY(class_date) AS weekday FROM attendance '
        'WHERE data_source=%s ORDER BY class_date', (TAG,))
    assert len(rows) == len(WORKING_DAYS), f'{len(rows)} generated dates vs {len(WORKING_DAYS)} working days'
    for row in rows:
        day = row['class_date']
        assert PREV_FIRST <= day <= PREV_LAST, f'date outside period: {day}'
        assert int(row['weekday']) != 6, f'Sunday attendance generated: {day}'
    assert {row['class_date'] for row in rows} == set(WORKING_DAYS)
    return f'{len(rows)} generated student attendance dates match the {len(WORKING_DAYS)} Mon-Sat working days of {PERIOD_LABEL}.'


def check_06_student_distribution():
    rows = DB.all('SELECT status, COUNT(*) AS n FROM attendance WHERE data_source=%s '
                  'GROUP BY status', (TAG,))
    counts = {row['status']: int(row['n']) for row in rows}
    assert set(counts) <= {'present', 'absent', 'late'}, f'statuses {counts}'
    total = sum(counts.values())
    assert total == 840, f'expected 840 student attendance rows, found {total}'
    absent_pct = 100.0 * counts.get('absent', 0) / total
    assert counts.get('present', 0) > 0 and counts.get('late', 0) > 0
    assert 8.0 <= absent_pct <= 15.0, f'absent rate {absent_pct:.1f}% is outside 8-15%'
    return (f"present={counts['present']} ({100*counts['present']/total:.1f}%), "
            f"absent={counts['absent']} ({absent_pct:.1f}%), "
            f"late={counts['late']} ({100*counts['late']/total:.1f}%).")


def check_07_faculty_distribution():
    rows = DB.all('SELECT status, COUNT(*) AS n FROM faculty_attendance WHERE data_source=%s '
                  'GROUP BY status', (TAG,))
    counts = {row['status']: int(row['n']) for row in rows}
    assert set(counts) <= {'present', 'absent', 'leave', 'late'}, f'statuses {counts}'
    total = sum(counts.values())
    assert total == 75, f'expected 75 generated faculty rows, found {total}'
    generated_dates = {row['attendance_date'] for row in DB.all(
        'SELECT DISTINCT attendance_date FROM faculty_attendance WHERE data_source=%s',
        (TAG,))}
    all_dates = {row['attendance_date'] for row in DB.all(
        'SELECT DISTINCT attendance_date FROM faculty_attendance '
        'WHERE attendance_date BETWEEN %s AND %s', (PREV_FIRST, PREV_LAST))}
    assert generated_dates <= set(WORKING_DAYS)
    assert all_dates == set(WORKING_DAYS), \
        f'combined faculty attendance covers {len(all_dates)} of {len(WORKING_DAYS)} working days'
    return (f"present={counts.get('present', 0)}, absent={counts.get('absent', 0)}, "
            f"late={counts.get('late', 0)}; official + generated rows cover all "
            f'{len(WORKING_DAYS)} working days without overwriting official records.')


def check_08_exam_coverage():
    exams = DB.one('SELECT COUNT(*) AS n FROM examinations WHERE data_source=%s', (TAG,))['n']
    subjects = DB.one('SELECT COUNT(*) AS n FROM exam_subjects WHERE data_source=%s',
                      (TAG,))['n']
    results = DB.one('SELECT COUNT(*) AS n FROM results WHERE data_source=%s', (TAG,))['n']
    groups = DB.all('SELECT course_id, semester, COUNT(*) AS n FROM examinations '
                    'WHERE data_source=%s GROUP BY course_id, semester', (TAG,))
    students_with_results = DB.one(
        'SELECT COUNT(DISTINCT student_id) AS n FROM results WHERE data_source=%s',
        (TAG,))['n']
    assert (exams, subjects, results) == (8, 20, 80), (exams, subjects, results)
    assert len(groups) == 4, f'expected 4 student groups, found {len(groups)}'
    assert students_with_results == len(STUDENTS), \
        f'{students_with_results} students with results vs {len(STUDENTS)} active'
    attempts = DB.all(
        'SELECT student_id, examination_id, COUNT(*) AS n FROM results '
        'WHERE data_source=%s GROUP BY student_id, examination_id', (TAG,))
    assert all(int(row['n']) > 0 for row in attempts)
    assert all(len([a for a in attempts if a['student_id'] == student['id']]) >= 2
               for student in STUDENTS), 'a student has fewer than two exam attempts'
    return (f'{exams} exams / {subjects} subjects / {results} results; '
            f'all {len(STUDENTS)} students have at least two exam attempts across four groups.')


def check_09_result_integrity():
    rows = DB.all('SELECT * FROM results WHERE data_source=%s', (TAG,))
    full_marks = set()
    failed = 0
    for row in rows:
        internal = float(row['internal_marks'])
        external = float(row['external_marks'])
        total = float(row['total_marks'])
        maximum = float(row['max_marks'])
        percentage = float(row['percentage'])
        assert abs(internal + external - total) < 0.01, f"total mismatch on result {row['id']}"
        assert total <= maximum, f"result {row['id']} exceeds maximum"
        expected_pct = round(total / maximum * 100, 2)
        assert abs(percentage - expected_pct) < 0.02, f"percentage mismatch on result {row['id']}"
        expected_status = 'pass' if expected_pct >= 40 else 'fail'
        assert row['status'] == expected_status, f"status mismatch on result {row['id']}"
        if percentage >= 100:
            full_marks.add(row['student_id'])
        if row['status'] == 'fail':
            failed += 1
    assert len(full_marks) == 3, f'expected 3 students with full marks, found {len(full_marks)}'
    assert failed == 14, f'expected 14 failed subject results, found {failed}'
    return (f'{len(rows)} results validated; totals, percentages and pass/fail are consistent; '
            f'3 students have full marks and {failed} subject results are fails.')


def check_10_library_coverage():
    rows = DB.all(
        'SELECT student_id, COUNT(*) AS total, SUM(status="issued") AS active '
        'FROM book_issues WHERE data_source=%s GROUP BY student_id', (TAG,))
    by_student = {row['student_id']: row for row in rows}
    assert set(by_student) == {student['id'] for student in STUDENTS}, \
        'generated library issues do not cover every active student'
    total = sum(int(row['total']) for row in rows)
    active = sum(int(row['active'] or 0) for row in rows)
    assert total == 16 and active == 10, (total, active)
    assert sum(1 for row in rows if int(row['total']) == 1) == 8
    assert sum(1 for row in rows if int(row['total']) == 2) == 4
    return (f'{total} generated issues for {len(rows)} students: 10 active, 6 returned; '
            '8 students hold one book and 4 hold two.')


def check_11_library_availability():
    books = DB.all('SELECT id, title, quantity, available FROM library_books')
    for book in books:
        active = DB.one('SELECT COUNT(*) AS n FROM book_issues WHERE book_id=%s '
                        'AND status="issued"', (book['id'],))['n']
        expected = int(book['quantity']) - int(active)
        assert int(book['available']) == expected, \
            f"{book['title']}: available {book['available']} != {expected}"
        assert int(book['available']) >= 0
    totals = DB.one(
        'SELECT COUNT(*) AS titles, SUM(quantity) AS copies, SUM(available) AS available '
        'FROM library_books')
    assert int(totals['copies']) == 21 and int(totals['available']) == 7
    return 'Availability matches quantity minus active issues for every title (21 copies, 7 available, 14 on loan).'


def check_12_today_schedule():
    weekday = TODAY.strftime('%A')
    rows = DB.all(
        'SELECT course_id, semester, faculty_id, COUNT(*) AS n FROM timetables '
        'WHERE day_of_week=%s GROUP BY course_id, semester, faculty_id', (weekday,))
    total = sum(int(row['n']) for row in rows)
    faculty = {row['faculty_id'] for row in rows}
    assert total == 6, f'expected 6 timetable slots for {weekday}, found {total}'
    assert len(faculty) == 2, f'expected 2 faculty teaching today, found {len(faculty)}'
    assert all(int(row['course_id']) == 7 and int(row['semester']) == 1 for row in rows)
    return f'{weekday}, {TODAY.isoformat()}: 6 existing timetable slots, 2 faculty, BCA semester 1.'


def check_13_admin_dashboard():
    assert ADMIN_CLIENT is not None, 'no active admin account'
    response, html = get_html(ADMIN_CLIENT, '/')
    assert response.status_code == 200, f'HTTP {response.status_code}'
    for text in ("Today's class timetable", 'Student attendance today',
                 'Faculty attendance today', 'Examination performance',
                 'Upcoming examinations', 'Books Issued'):
        assert text in html, f'admin dashboard missing {text!r}'
    first_slot = DB.one(
        'SELECT t.start_time, s.name AS subject_name FROM timetables t '
        'JOIN subjects s ON s.id=t.subject_id WHERE t.day_of_week=%s '
        'ORDER BY t.start_time LIMIT 1', (TODAY.strftime('%A'),))
    assert first_slot and first_slot['subject_name'] in html
    return "Admin dashboard renders today's timetable, attendance, exam performance, library and upcoming exams from live queries."


def check_14_faculty_dashboards():
    for member in FACULTY:
        client = client_for(member['user_id'])
        response, html = get_html(client, '/')
        assert response.status_code == 200, f"{member['faculty_id']} HTTP {response.status_code}"
        for text in (member['first_name'], 'Attendance overview', 'Assigned courses',
                     "Today's schedule", 'Upcoming examinations', 'Recent assignments'):
            assert text in html, f"{member['faculty_id']} dashboard missing {text!r}"
        own = client.get(f"/faculty/{member['id']}")
        assert own.status_code == 200, f"{member['faculty_id']} own profile HTTP {own.status_code}"
        other = next((item for item in FACULTY if item['id'] != member['id']), None)
        if other:
            forbidden = client.get(f"/faculty/{other['id']}")
            assert forbidden.status_code == 403, \
                f"{member['faculty_id']} can open {other['faculty_id']} profile"
    return f'All {len(FACULTY)} faculty dashboards render own data; cross-faculty profile access returns 403.'


def check_15_student_dashboards():
    for student in STUDENTS:
        client = client_for(student['user_id'])
        response, html = get_html(client, '/')
        assert response.status_code == 200, f"{student['student_id']} HTTP {response.status_code}"
        for text in (student['first_name'], 'My attendance', 'Late:',
                     'Latest examination result', 'Internal', 'External',
                     'Upcoming examinations'):
            assert text in html, f"{student['student_id']} dashboard missing {text!r}"
        latest_subject = DB.one(
            'SELECT sub.name AS subject_name FROM results r '
            'JOIN examinations e ON e.id=r.examination_id '
            'JOIN subjects sub ON sub.id=r.subject_id '
            'WHERE r.student_id=%s ORDER BY e.start_date DESC, sub.name LIMIT 1',
            (student['id'],))
        assert latest_subject and latest_subject['subject_name'] in html, \
            f"{student['student_id']} latest subject marks not rendered"
    return f'All {len(STUDENTS)} student dashboards render attendance, late days, subject-wise marks, overall result and upcoming exams.'


def check_16_report_pages():
    pages = {
        '/reports/': 'Data export',
        '/reports/students': 'Student Report',
        '/reports/faculty': 'Faculty Report',
        '/reports/attendance': 'Attendance Analytics',
        '/reports/faculty-attendance': 'Faculty Attendance',
        '/reports/fees': 'Fee Collection',
        '/reports/exams': 'Examination Performance',
        '/reports/library': 'Catalogue',
        '/reports/subjects': 'Subject Allocation',
    }
    for path, marker in pages.items():
        response, html = get_html(ADMIN_CLIENT, path)
        assert response.status_code == 200, f'{path} HTTP {response.status_code}'
        assert marker in html, f'{path} missing {marker!r}'
    response, html = get_html(ADMIN_CLIENT, '/reports/attendance')
    assert PERIOD_LABEL in html and 'Late' in html
    return f'All {len(pages)} report pages render; attendance defaults to {PERIOD_LABEL} and shows late arrivals.'


def check_17_csv_exports():
    expected_rows = {
        'students': DB.one('SELECT COUNT(*) AS n FROM students')['n'],
        'faculty': DB.one('SELECT COUNT(*) AS n FROM faculty')['n'],
        'fees': DB.one('SELECT COUNT(*) AS n FROM payments')['n'],
        'attendance': DB.one(
            'SELECT COUNT(DISTINCT student_id) AS n FROM attendance '
            'WHERE YEAR(class_date)=%s AND MONTH(class_date)=%s',
            (PREV_FIRST.year, PREV_FIRST.month))['n'],
        'faculty_attendance': DB.one(
            'SELECT COUNT(DISTINCT faculty_id) AS n FROM faculty_attendance '
            'WHERE YEAR(attendance_date)=%s AND MONTH(attendance_date)=%s',
            (PREV_FIRST.year, PREV_FIRST.month))['n'],
        'exam_results': DB.one('SELECT COUNT(*) AS n FROM results')['n'],
        'library': DB.one('SELECT COUNT(*) AS n FROM library_books')['n'],
    }
    total = 0
    for kind, headers in CSV_HEADERS.items():
        response = ADMIN_CLIENT.get(f'/reports/export/{kind}.csv')
        assert response.status_code == 200, f'{kind} CSV HTTP {response.status_code}'
        assert response.data.startswith(b'\xef\xbb\xbf'), f'{kind} CSV missing BOM'
        assert response.headers.get('Content-Type', '').lower().startswith('text/csv')
        assert f'{kind}_report.csv' in response.headers.get('Content-Disposition', '')
        reader = csv.DictReader(io.StringIO(response.data.decode('utf-8-sig')))
        assert reader.fieldnames == headers, f'{kind} headers {reader.fieldnames!r}'
        rows = list(reader)
        assert len(rows) == int(expected_rows[kind]), \
            f'{kind} CSV {len(rows)} rows vs database {expected_rows[kind]}'
        total += len(rows)
    return f'7 CSV exports verified with BOM, MIME type, filenames, exact headers and {total} total rows.'


def check_18_no_flagged_rows():
    for table in ISSUE_TABLES:
        count = DB.one(f'SELECT COUNT(*) AS n FROM {table} WHERE is_demo=1')['n']
        assert int(count) == 0, f'{table} has {count} flagged rows'
    setting = DB.one("SELECT setting_value FROM system_settings WHERE setting_key='demo_data_loaded'")
    assert setting is None, 'legacy generated-data setting is still present'
    return f'{len(ISSUE_TABLES)} tables have zero flagged rows; no legacy generated-data setting exists.'


def check_19_role_boundaries():
    student = STUDENTS[0]
    faculty = FACULTY[0]
    other_faculty = FACULTY[1]
    student_client = client_for(student['user_id'])
    faculty_client = client_for(faculty['user_id'])
    assert ADMIN_CLIENT.get('/students/').status_code == 200
    assert ADMIN_CLIENT.get(f"/faculty/{faculty['id']}").status_code == 200
    assert ADMIN_CLIENT.get('/settings/').status_code == 200
    assert student_client.get('/students/').status_code == 403
    assert student_client.get(f"/faculty/{faculty['id']}").status_code == 403
    assert student_client.get('/settings/').status_code == 403
    assert faculty_client.get('/settings/').status_code == 403
    assert faculty_client.get(f"/faculty/{other_faculty['id']}").status_code == 403
    assert faculty_client.get(f"/faculty/{faculty['id']}").status_code == 200
    return 'Admin access allowed; student blocked from directories/settings/faculty; faculty blocked from settings and other faculty profiles.'


def check_20_idempotency():
    tables = ('attendance', 'faculty_attendance', 'examinations', 'exam_subjects',
              'results', 'book_issues')
    before = {table: DB.one(f'SELECT COUNT(*) AS n FROM {table} WHERE data_source=%s',
                            (TAG,))['n'] for table in tables}
    result = subprocess.run(
        [sys.executable, str(GENERATOR)], cwd=BASE_DIR, capture_output=True,
        text=True, timeout=180)
    assert result.returncode == 0, f'generator re-run failed: {result.stderr[-500:]}'
    after = {table: DB.one(f'SELECT COUNT(*) AS n FROM {table} WHERE data_source=%s',
                           (TAG,))['n'] for table in tables}
    assert before == after, f'counts changed on re-run: {before} -> {after}'
    return 'Generator re-run completed without creating duplicate rows; all batch counts remained identical.'


CHECKS = [
    ('01 Schema migration', check_01_schema),
    ('02 Backup and generation report', check_02_backup_and_report),
    ('03 Generated row counts', check_03_generated_counts),
    ('04 Student/faculty coverage', check_04_coverage),
    ('05 Student attendance calendar', check_05_student_calendar),
    ('06 Student attendance distribution', check_06_student_distribution),
    ('07 Faculty attendance distribution', check_07_faculty_distribution),
    ('08 Examination and result coverage', check_08_exam_coverage),
    ('09 Result integrity and grades', check_09_result_integrity),
    ('10 Library issue coverage', check_10_library_coverage),
    ('11 Library availability consistency', check_11_library_availability),
    ('12 Today timetable and schedules', check_12_today_schedule),
    ('13 Admin dashboard', check_13_admin_dashboard),
    ('14 Faculty dashboards and privacy', check_14_faculty_dashboards),
    ('15 Student dashboards', check_15_student_dashboards),
    ('16 Report pages', check_16_report_pages),
    ('17 CSV exports', check_17_csv_exports),
    ('18 No flagged rows', check_18_no_flagged_rows),
    ('19 Role boundaries', check_19_role_boundaries),
    ('20 Idempotent regeneration', check_20_idempotency),
]


def main():
    print(f'Showcase batch: {TAG} ({PERIOD_LABEL})')
    print(f'Today: {TODAY.isoformat()} ({TODAY.strftime("%A")})')
    print('-' * 78)
    try:
        for name, func in CHECKS:
            status_check(name, func)
    finally:
        DB.close()
    passed = sum(1 for result in CHECK_RESULTS if result['status'] == 'PASS')
    failed = len(CHECK_RESULTS) - passed
    payload = {
        'generated_at': college_now().isoformat(sep=' '),
        'timezone': 'Asia/Kolkata',
        'batch_tag': TAG,
        'period': {'first': PREV_FIRST.isoformat(), 'last': PREV_LAST.isoformat(),
                   'label': PERIOD_LABEL, 'working_days': len(WORKING_DAYS)},
        'checks_total': len(CHECK_RESULTS),
        'checks_passed': passed,
        'checks_failed': failed,
        'results': CHECK_RESULTS,
    }
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    report_path = BACKUP_DIR / f'showcase_final_checks_{TAG}_{college_now():%Y%m%d_%H%M%S}.json'
    report_path.write_text(json.dumps(payload, indent=2), encoding='utf-8')
    print('-' * 78)
    print(f'FINAL CHECKS: {passed}/{len(CHECK_RESULTS)} passed, {failed} failed')
    print(f'Report written to {report_path}')
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    main()
