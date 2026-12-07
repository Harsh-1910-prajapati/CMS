"""End-to-end smoke test for the College Management System.

The suite is self-contained: it creates its own temporary real records
(is_demo = 0) and users, exercises all three roles, PDF/CSV downloads, CSRF
and role checks, the main create/edit/delete workflows, and the newly fixed
CSV, timetable and profile behaviour. All fixtures are removed afterwards.

Run with:
    .venv\\Scripts\\python.exe tests\\smoke_test.py
"""
import csv
import io
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, BASE_DIR)

from werkzeug.security import generate_password_hash  # noqa: E402

from app import create_app  # noqa: E402
from app.db import execute as raw_execute, get_db, query  # noqa: E402

FAILURES = []
CHECKS = 0

CSV_HEADERS = {
    'students': ['Student ID', 'Name', 'Email', 'Phone', 'Department',
                 'Course', 'Semester', 'Status'],
    'faculty': ['Faculty ID', 'Name', 'Email', 'Phone', 'Department',
                'Designation', 'Qualification'],
    'fees': ['Receipt', 'Student ID', 'Name', 'Semester', 'Amount',
             'Method', 'Date'],
}

DEMO_FLAG_TABLES = [
    'users', 'students', 'faculty', 'departments', 'courses', 'subjects',
    'attendance', 'faculty_attendance', 'examinations', 'results', 'fees',
    'payments', 'timetables', 'notices', 'events', 'library_books',
    'book_issues', 'complaints', 'assignments',
]


def cleanup(sql, params=None):
    """Test-only DML: commit immediately so request transactions stay clean."""
    raw_execute(sql, params)
    get_db().commit()


def check(client, url, label):
    global CHECKS
    CHECKS += 1
    try:
        response = client.get(url)
    except Exception as exc:  # noqa: BLE001 - smoke test reports all failures
        FAILURES.append(f'{label} {url}: EXCEPTION {exc}')
        return
    if response.status_code not in (200, 302):
        FAILURES.append(f'{label} {url}: HTTP {response.status_code}')
        return
    if url.endswith('.pdf') and response.status_code == 200:
        if not response.data.startswith(b'%PDF'):
            FAILURES.append(f'{label} {url}: PDF content invalid')


def expect(condition, message):
    global CHECKS
    CHECKS += 1
    if not condition:
        FAILURES.append(message)


def token_from(html):
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"',
                      html.decode('utf-8', 'ignore'))
    return match.group(1) if match else None


def csrf_for(client):
    """Fetch the session CSRF token from any form the role can open."""
    for url in ('/auth/profile', '/assignments/add', '/complaints/add', '/attendance/mark'):
        token = token_from(client.get(url).data)
        if token:
            return token
    expect(False, 'No CSRF token found on any accessible form')
    return None


def post(client, url, data, token, label, expect_status=302):
    """Submit a form with a valid CSRF token and verify the response code."""
    global CHECKS
    CHECKS += 1
    payload = dict(data)
    payload['csrf_token'] = token
    try:
        response = client.post(url, data=payload)
    except Exception as exc:  # noqa: BLE001 - report rather than abort the suite
        FAILURES.append(f'{label} POST {url}: EXCEPTION {exc}')
        return None
    if response.status_code != expect_status:
        FAILURES.append(f'{label} POST {url}: HTTP {response.status_code} '
                        f'(expected {expect_status})')
    return response


def login(app, username, password):
    client = app.test_client()
    response = client.get('/auth/login')
    token = token_from(response.data)
    assert token, 'Login form did not contain a CSRF token'
    response = client.post('/auth/login', data={
        'username': username, 'password': password, 'csrf_token': token,
    })
    assert response.status_code == 302, f'Login failed for {username}: {response.status_code}'
    return client


def insert(sql, params=None):
    cursor = get_db().cursor()
    try:
        cursor.execute(sql, tuple(params or ()))
        return cursor.lastrowid
    finally:
        cursor.close()


def create_fixtures():
    """Create temporary real records that every test can safely reference."""
    admin = query('SELECT id, email, full_name, phone FROM users WHERE username = %s',
                  ('admin',), one=True)
    if not admin:
        raise RuntimeError('A real administrator account (admin) is required for the smoke test')

    today = date.today().isoformat()
    i = {'admin': admin['id'], 'admin_email': admin['email'],
         'admin_full_name': admin['full_name'], 'admin_phone': admin['phone'] or ''}

    i['department'] = insert(
        'INSERT INTO departments (code, name, hod_name, description) '
        'VALUES (%s,%s,%s,%s)', ('SMK-DEPT', 'Smoke Test Department', 'Test Head',
                                'Temporary department created by the smoke test'))
    i['course'] = insert(
        'INSERT INTO courses (code, name, degree_type, duration_years, department_id) '
        'VALUES (%s,%s,%s,%s,%s)', ('SMK-COURSE', 'Smoke Test Course', 'Bachelor', 3,
                                   i['department']))
    i['subject'] = insert(
        'INSERT INTO subjects (code, name, course_id, department_id, semester, credits, subject_type) '
        'VALUES (%s,%s,%s,%s,%s,%s,%s)',
        ('SMK-SUB', 'Smoke Test Subject', i['course'], i['department'], 1, 3, 'theory'))

    i['faculty_user'] = insert(
        'INSERT INTO users (username, email, password_hash, role, full_name, phone, must_change_password) '
        'VALUES (%s,%s,%s,%s,%s,%s,0)',
        ('smoke_faculty', 'smoke.faculty@example.test',
         generate_password_hash('SmokeFaculty@123'), 'faculty', 'Smoke Faculty',
         '+91 120 111 1111'))
    i['faculty'] = insert(
        'INSERT INTO faculty (faculty_id, user_id, first_name, last_name, email, phone, '
        'department_id, designation, qualification, join_date, status) '
        'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
        ('FAC-SMOKE-0001', i['faculty_user'], 'Smoke', 'Faculty',
         'smoke.faculty@example.test', '+91 120 111 1111', i['department'],
         'Assistant Professor', 'Ph.D.', today, 'active'))
    i['faculty2'] = insert(
        'INSERT INTO faculty (faculty_id, first_name, last_name, email, department_id, status) '
        'VALUES (%s,%s,%s,%s,%s,%s)',
        ('FAC-SMOKE-0002', 'Second', 'Faculty', 'smoke.faculty2@example.test',
         i['department'], 'active'))
    insert('INSERT INTO faculty_subjects (faculty_id, subject_id, semester, academic_year) '
           'VALUES (%s,%s,%s,%s)', (i['faculty'], i['subject'], 1, '2026-27'))

    i['student_user'] = insert(
        'INSERT INTO users (username, email, password_hash, role, full_name, phone, must_change_password) '
        'VALUES (%s,%s,%s,%s,%s,%s,0)',
        ('smoke_student', 'smoke.student@example.test',
         generate_password_hash('SmokeStudent@123'), 'student', 'Smoke Student',
         '+91 120 222 2222'))
    i['student'] = insert(
        'INSERT INTO students (student_id, user_id, first_name, last_name, email, phone, '
        'admission_date, department_id, course_id, semester, academic_year, status) '
        'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
        ('STU-SMOKE-0001', i['student_user'], 'Smoke', 'Student',
         'smoke.student@example.test', '+91 120 222 2222', today, i['department'],
         i['course'], 1, '2026-27', 'active'))
    insert('INSERT INTO enrollments (student_id, course_id, semester, academic_year) '
           'VALUES (%s,%s,%s,%s)', (i['student'], i['course'], 1, '2026-27'))

    i['exam'] = insert(
        'INSERT INTO examinations (name, exam_type, course_id, semester, academic_year, '
        'start_date, end_date, status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',
        ('SMOKE Examination', 'midterm', i['course'], 1, '2026-27', today, today, 'published'))
    insert('INSERT INTO exam_subjects (exam_id, subject_id, exam_date, max_marks) '
           'VALUES (%s,%s,%s,%s)', (i['exam'], i['subject'], today, 100))

    i['fee'] = insert(
        'INSERT INTO fees (student_id, semester, academic_year, fee_type, amount, paid_amount, '
        'due_date, status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',
        (i['student'], 1, 'SMOKE', 'SMOKE Test Fee', 100, 100, '2099-12-31', 'paid'))
    i['payment'] = insert(
        'INSERT INTO payments (receipt_no, fee_id, student_id, amount, method, payment_date, '
        'recorded_by, notes) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',
        ('RCP-SMOKE-0001', i['fee'], i['student'], 100, 'cash', today, i['admin'],
         'Temporary payment created by the smoke test'))

    i['slot'] = insert(
        'INSERT INTO timetables (course_id, department_id, semester, academic_year, day_of_week, '
        'period, start_time, end_time, subject_id, faculty_id, classroom) '
        'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
        (i['course'], i['department'], 1, 'SMOKE-YEAR', 'Monday', 1,
         '09:00:00', '09:50:00', i['subject'], i['faculty'], 'SMOKE-ROOM'))
    get_db().commit()
    return i


def cleanup_fixtures(i):
    """Remove every fixture, child rows first. Never touches unrelated data."""
    if not i:
        return
    student = i.get('student')
    faculty_ids = [x for x in (i.get('faculty'), i.get('faculty2')) if x]
    user_ids = [x for x in (i.get('faculty_user'), i.get('student_user')) if x]
    course = i.get('course')
    subject = i.get('subject')
    exam = i.get('exam')
    slot = i.get('slot')

    cleanup('DELETE FROM activities WHERE user_id IN (%s)' %
            (','.join(['%s'] * len(user_ids)) or 'NULL'), user_ids)
    cleanup('DELETE FROM payments WHERE student_id=%s OR receipt_no=%s',
            (student, 'RCP-SMOKE-0001'))
    cleanup('DELETE FROM fees WHERE student_id=%s', (student,))
    cleanup('DELETE FROM results WHERE student_id=%s OR examination_id=%s', (student, exam))
    cleanup('DELETE FROM exam_subjects WHERE exam_id=%s', (exam,))
    cleanup('DELETE FROM examinations WHERE id=%s', (exam,))
    cleanup('DELETE FROM attendance WHERE student_id=%s OR subject_id=%s', (student, subject))
    cleanup('DELETE FROM faculty_attendance WHERE faculty_id IN (%s)' %
            (','.join(['%s'] * len(faculty_ids)) or 'NULL'), faculty_ids)
    cleanup('DELETE FROM timetables WHERE id=%s OR course_id=%s', (slot, course))
    faculty_marks = ','.join(['%s'] * len(faculty_ids)) or 'NULL'
    cleanup(f'DELETE FROM assignments WHERE faculty_id IN ({faculty_marks}) '
            'OR course_id=%s OR subject_id=%s', faculty_ids + [course, subject])
    cleanup('DELETE FROM complaints WHERE student_id=%s', (student,))
    cleanup('DELETE FROM book_issues WHERE student_id=%s '
            'OR book_id IN (SELECT id FROM library_books WHERE title LIKE %s)',
            (student, 'SMOKE Test Book %'))
    cleanup('DELETE FROM library_books WHERE title LIKE %s', ('SMOKE Test Book %',))
    cleanup('DELETE FROM notices WHERE title=%s', ('SMOKE Test Notice',))
    cleanup('DELETE FROM events WHERE title=%s', ('SMOKE Test Event',))
    cleanup(f'DELETE FROM faculty_subjects WHERE faculty_id IN ({faculty_marks}) '
            'OR subject_id=%s', faculty_ids + [subject])
    cleanup('DELETE FROM enrollments WHERE student_id=%s', (student,))
    cleanup('DELETE FROM students WHERE id=%s', (student,))
    cleanup('DELETE FROM faculty WHERE id IN (%s)' %
            (','.join(['%s'] * len(faculty_ids)) or 'NULL'), faculty_ids)
    cleanup('DELETE FROM users WHERE id IN (%s)' %
            (','.join(['%s'] * len(user_ids)) or 'NULL'), user_ids)
    cleanup('DELETE FROM subjects WHERE id=%s', (subject,))
    cleanup('DELETE FROM courses WHERE id=%s', (course,))
    cleanup('DELETE FROM departments WHERE id=%s', (i.get('department'),))


def admin_urls(i):
    return [
        '/', '/students/', '/students/add', f"/students/{i['student']}",
        f"/students/{i['student']}/edit",
        '/faculty/', '/faculty/add', f"/faculty/{i['faculty']}",
        f"/faculty/{i['faculty']}/edit", f"/faculty/{i['faculty']}/subjects",
        '/departments/', '/departments/add', f"/departments/{i['department']}/edit",
        '/courses/', '/courses/add', '/courses/overview', '/courses/subjects/',
        '/courses/subjects/add', '/attendance/', '/attendance/mark', '/attendance/faculty',
        '/attendance/report', f"/attendance/student/{i['student']}",
        '/examinations/', '/examinations/create', f"/examinations/{i['exam']}/edit",
        f"/examinations/{i['exam']}/schedule", f"/examinations/{i['exam']}/schedule/edit",
        '/examinations/marks', '/examinations/results',
        f"/examinations/results/student/{i['student']}",
        f"/examinations/results/student/{i['student']}/detail/{i['exam']}",
        f"/examinations/results/student/{i['student']}/marksheet/{i['exam']}.pdf",
        '/fees/', '/fees/add', '/fees/generate', f"/fees/{i['fee']}/edit",
        f"/fees/{i['fee']}/pay", '/fees/payments',
        f"/fees/payment/{i['payment']}/receipt.pdf",
        '/timetable/', '/timetable/add', f"/timetable/{i['slot']}/edit",
        '/timetable/faculty', '/notices/', '/notices/add', '/events/', '/events/add',
        '/library/', '/library/add', '/library/issues', '/library/issue',
        '/complaints/', '/complaints/add', '/assignments/', '/assignments/add',
        '/reports/', '/reports/students', '/reports/faculty', '/reports/attendance',
        '/reports/fees', '/reports/exams', '/reports/export/students.csv',
        '/reports/export/faculty.csv', '/reports/export/fees.csv',
        '/settings/', '/settings/users', '/settings/users/add',
        f"/settings/users/{i['faculty_user']}/reset", '/auth/profile',
    ]


def faculty_urls(i):
    return [
        '/', '/students/', f"/students/{i['student']}", '/courses/', '/courses/overview',
        '/courses/subjects/', '/attendance/', '/attendance/mark', '/attendance/report',
        f"/attendance/student/{i['student']}", '/examinations/', '/examinations/marks',
        '/examinations/results', f"/examinations/results/student/{i['student']}",
        f"/examinations/results/student/{i['student']}/detail/{i['exam']}",
        f"/examinations/results/student/{i['student']}/marksheet/{i['exam']}.pdf",
        f"/faculty/{i['faculty']}", '/timetable/', '/timetable/faculty',
        '/notices/', '/events/', '/library/', '/library/issues', '/reports/',
        '/reports/students', '/reports/attendance', '/reports/exams',
        '/assignments/', '/assignments/add', '/auth/profile',
    ]


def student_urls(i):
    return [
        '/', '/attendance/', '/attendance/my', '/attendance/report', '/examinations/',
        '/examinations/my-results',
        f"/examinations/results/student/{i['student']}/detail/{i['exam']}",
        f"/examinations/results/student/{i['student']}/marksheet/{i['exam']}.pdf",
        '/fees/', '/fees/payments', f"/fees/payment/{i['payment']}/receipt.pdf",
        '/timetable/', '/notices/', '/events/', '/library/', '/complaints/',
        '/complaints/add', '/assignments/', '/auth/profile',
    ]


def admin_post_tests(client):
    # CSRF must be enforced.
    global CHECKS
    CHECKS += 1
    response = client.post('/departments/add', data={'code': 'ZZTEST', 'name': 'Smoke Test Dept'})
    if response.status_code != 400:
        FAILURES.append(f'CSRF check: expected HTTP 400, got {response.status_code}')

    page = client.get('/departments/add')
    token = token_from(page.data)
    CHECKS += 1
    if not token:
        FAILURES.append('Department form: no CSRF token')
        return
    response = client.post('/departments/add', data={
        'csrf_token': token, 'code': 'ZZTEST', 'name': 'Smoke Test Department',
        'hod_name': 'Test Head', 'description': 'Temporary smoke-test record',
    })
    CHECKS += 1
    if response.status_code != 302:
        FAILURES.append(f'Department create: HTTP {response.status_code}')
        return
    row = query('SELECT id FROM departments WHERE code = %s', ('ZZTEST',), one=True)
    CHECKS += 1
    if not row:
        FAILURES.append('Department create: row not found')
        return
    record_id = row['id']

    token = token_from(client.get(f'/departments/{record_id}/edit').data) or token
    response = client.post(f'/departments/{record_id}/edit', data={
        'csrf_token': token, 'code': 'ZZTEST', 'name': 'Smoke Test Department (Updated)',
        'hod_name': 'Updated Head', 'description': 'Updated',
    })
    CHECKS += 1
    if response.status_code != 302:
        FAILURES.append(f'Department edit: HTTP {response.status_code}')

    response = client.post(f'/departments/{record_id}/delete', data={'csrf_token': token})
    CHECKS += 1
    if response.status_code != 302:
        FAILURES.append(f'Department delete: HTTP {response.status_code}')
    expect(not query('SELECT id FROM departments WHERE code = %s', ('ZZTEST',), one=True),
           'Department delete: row still present')


def crud_cycle(client, token, base, table, code_field, code_value, data):
    """Generic add/edit/delete exercise for config-driven modules."""
    cleanup(f'DELETE FROM {table} WHERE {code_field} = %s', (code_value,))
    post(client, f'{base}/add', data, token, f'{table} create')
    row = query(f'SELECT id FROM {table} WHERE {code_field} = %s', (code_value,), one=True)
    expect(row is not None, f'{table} create: row not found')
    if not row:
        return
    post(client, f"{base}/{row['id']}/edit", data, token, f'{table} edit')
    post(client, f"{base}/{row['id']}/delete", {}, token, f'{table} delete')
    expect(not query(f'SELECT id FROM {table} WHERE {code_field} = %s', (code_value,), one=True),
           f'{table} delete: row still present')


def attendance_post_tests(client, token, i):
    day = '2019-01-07'
    cleanup('DELETE FROM attendance WHERE student_id=%s AND subject_id=%s AND class_date=%s',
            (i['student'], i['subject'], day))
    cleanup('DELETE FROM faculty_attendance WHERE faculty_id=%s AND attendance_date=%s',
            (i['faculty'], day))
    post(client, '/attendance/mark', {
        'subject_id': i['subject'], 'class_date': day,
        f'status_{i["student"]}': 'present',
    }, token, 'Student attendance mark')
    record = query('SELECT status FROM attendance WHERE student_id=%s AND subject_id=%s '
                   'AND class_date=%s', (i['student'], i['subject'], day), one=True)
    expect(record and record['status'] == 'present', 'Student attendance: record not saved')

    post(client, '/attendance/faculty', {
        'attendance_date': day, f'faculty_{i["faculty"]}': 'present',
    }, token, 'Faculty attendance mark', expect_status=200)
    frecord = query('SELECT status FROM faculty_attendance WHERE faculty_id=%s '
                    'AND attendance_date=%s', (i['faculty'], day), one=True)
    expect(frecord and frecord['status'] == 'present', 'Faculty attendance: record not saved')

    cleanup('DELETE FROM attendance WHERE student_id=%s AND subject_id=%s AND class_date=%s',
            (i['student'], i['subject'], day))
    cleanup('DELETE FROM faculty_attendance WHERE faculty_id=%s AND attendance_date=%s',
            (i['faculty'], day))


def marks_post_tests(client, token, i):
    key = (i['student'], i['subject'], i['exam'])
    previous = query('SELECT * FROM results WHERE student_id=%s AND subject_id=%s '
                     'AND examination_id=%s', key, one=True)
    post(client, '/examinations/marks', {
        'exam_id': i['exam'], 'subject_id': i['subject'],
        f'internal_{i["student"]}': '50', f'external_{i["student"]}': '50',
    }, token, 'Marks entry', expect_status=200)
    result = query('SELECT * FROM results WHERE student_id=%s AND subject_id=%s '
                   'AND examination_id=%s', key, one=True)
    expect(result is not None, 'Marks entry: result row not found')
    if result:
        expect(float(result['total_marks']) == 100.0,
               'Marks entry: total marks were not calculated correctly')
        expect(result['status'] == 'pass', 'Marks entry: result status is not pass')
    if previous:
        cleanup('UPDATE results SET internal_marks=%s, external_marks=%s, total_marks=%s, '
                'max_marks=%s, percentage=%s, grade=%s, status=%s, published_at=%s WHERE id=%s',
                (previous['internal_marks'], previous['external_marks'], previous['total_marks'],
                 previous['max_marks'], previous['percentage'], previous['grade'],
                 previous['status'], previous['published_at'], previous['id']))
    elif result:
        cleanup('DELETE FROM results WHERE id=%s', (result['id'],))


def fees_post_tests(client, student_client, token, i):
    fee_type = 'SMOKE Test Fee'
    cleanup('DELETE FROM payments WHERE reference_no=%s', ('SMOKE-FEE-REF',))
    cleanup('DELETE FROM fees WHERE student_id=%s AND fee_type=%s AND academic_year=%s',
            (i['student'], fee_type, 'SMOKE-EXTRA'))
    post(client, '/fees/add', {
        'student_id': i['student'], 'semester': '1', 'academic_year': 'SMOKE-EXTRA',
        'fee_type': fee_type, 'amount': '10', 'due_date': '2099-12-31',
    }, token, 'Fee create')
    fee = query('SELECT * FROM fees WHERE student_id=%s AND fee_type=%s AND academic_year=%s',
                (i['student'], fee_type, 'SMOKE-EXTRA'), one=True)
    expect(fee is not None, 'Fee create: row not found')
    if not fee:
        return
    post(client, f"/fees/{fee['id']}/pay", {
        'amount': '10', 'payment_date': date.today().isoformat(), 'method': 'cash',
        'reference_no': 'SMOKE-FEE-REF', 'notes': 'Smoke test payment',
    }, token, 'Fee payment')
    payment = query('SELECT * FROM payments WHERE reference_no=%s', ('SMOKE-FEE-REF',), one=True)
    expect(payment is not None, 'Fee payment: payment row not found')
    if payment:
        expect(int(payment['student_id']) == int(i['student']),
               'Fee payment: wrong student id')
        expect(int(payment['fee_id']) == int(fee['id']), 'Fee payment: wrong fee id')
        check(student_client, f"/fees/payment/{payment['id']}/receipt.pdf", 'student fee receipt')
        cleanup('DELETE FROM payments WHERE id=%s', (payment['id'],))
    cleanup('DELETE FROM fees WHERE id=%s', (fee['id'],))


def timetable_post_tests(client, token, i):
    cleanup("DELETE FROM timetables WHERE classroom='SMOKE-ROOM-2' AND academic_year='SMOKE-YEAR'")
    data = {
        'course_id': i['course'], 'department_id': i['department'], 'semester': '1',
        'academic_year': 'SMOKE-YEAR', 'day_of_week': 'Tuesday', 'period': '2',
        'start_time': '09:50', 'end_time': '10:40', 'subject_id': i['subject'],
        'faculty_id': i['faculty'], 'classroom': 'SMOKE-ROOM-2',
    }
    post(client, '/timetable/add', data, token, 'Timetable create')
    slot = query("SELECT id FROM timetables WHERE classroom='SMOKE-ROOM-2' "
                 "AND academic_year='SMOKE-YEAR'", one=True)
    expect(slot is not None, 'Timetable create: slot not found')
    if slot:
        post(client, '/timetable/add', data, token, 'Timetable conflict', expect_status=200)
        count = query("SELECT COUNT(*) AS n FROM timetables WHERE classroom='SMOKE-ROOM-2' "
                      "AND academic_year='SMOKE-YEAR'", one=True)['n']
        expect(count == 1, f'Timetable conflict: expected 1 slot, found {count}')

        # Moving this slot onto the fixture's Monday period-1 class must fail.
        edited = dict(data)
        edited.update({'day_of_week': 'Monday', 'period': '1',
                       'start_time': '09:00', 'end_time': '09:50',
                       'classroom': 'SMOKE-ROOM'})
        post(client, f"/timetable/{slot['id']}/edit", edited, token,
             'Timetable edit conflict', expect_status=200)
        unchanged = query('SELECT day_of_week, period, classroom FROM timetables '
                          'WHERE id=%s', (slot['id'],), one=True)
        expect(unchanged and unchanged['day_of_week'] == 'Tuesday'
               and int(unchanged['period']) == 2
               and unchanged['classroom'] == 'SMOKE-ROOM-2',
               'Timetable edit conflict: slot was changed despite clash')

        post(client, f"/timetable/{slot['id']}/delete", {}, token, 'Timetable delete')
        expect(not query('SELECT id FROM timetables WHERE id=%s', (slot['id'],), one=True),
               'Timetable delete: row still present')


def library_post_tests(client, token, i):
    titles = ('SMOKE Test Book A', 'SMOKE Test Book B')
    cleanup('DELETE FROM book_issues WHERE book_id IN '
            '(SELECT id FROM library_books WHERE title LIKE %s)', ('SMOKE Test Book %',))
    cleanup('DELETE FROM library_books WHERE title LIKE %s', ('SMOKE Test Book %',))
    for index, title in enumerate(titles):
        post(client, '/library/add', {
            'title': title, 'author': 'Smoke Author', 'isbn': '',
            'publisher': 'Smoke Press', 'category': 'Test', 'quantity': '2',
            'shelf_location': f'S-{index}',
        }, token, f'Library book {index + 1} create')
    books = query('SELECT * FROM library_books WHERE title LIKE %s ORDER BY id',
                  ('SMOKE Test Book %',))
    expect(len(books) == 2, f'Library books: expected 2 rows, found {len(books)}')
    expect(all(book['isbn'] is None for book in books),
           'Library books: empty ISBN was not stored as NULL')
    if len(books) < 2:
        return
    post(client, '/library/issue', {
        'book_id': books[0]['id'], 'student_id': i['student'], 'due_date': '2099-12-31',
    }, token, 'Book issue')
    issue = query("SELECT * FROM book_issues WHERE book_id=%s AND status='issued' "
                  'ORDER BY id DESC LIMIT 1', (books[0]['id'],), one=True)
    expect(issue is not None, 'Book issue: issue row not found')
    if issue:
        post(client, f"/library/{issue['id']}/return", {}, token, 'Book return')
        returned = query('SELECT status FROM book_issues WHERE id=%s', (issue['id'],), one=True)
        expect(returned and returned['status'] == 'returned', 'Book return: status not updated')
    for book in books:
        cleanup('DELETE FROM book_issues WHERE book_id=%s', (book['id'],))
        post(client, f"/library/{book['id']}/delete", {}, token, 'Library book delete')
    expect(not query('SELECT id FROM library_books WHERE title LIKE %s', ('SMOKE Test Book %',)),
           'Library books: test rows still present')


def complaint_post_tests(admin_client, student_client, admin_token, student_token, i):
    title = 'SMOKE Test Complaint'
    cleanup('DELETE FROM complaints WHERE subject=%s', (title,))
    post(student_client, '/complaints/add', {
        'subject': title, 'student_id': i['student'], 'category': 'other',
        'priority': 'low', 'description': 'Temporary complaint created by the smoke test.',
    }, student_token, 'Complaint create (student)')
    row = query('SELECT * FROM complaints WHERE subject=%s ORDER BY id DESC LIMIT 1',
                (title,), one=True)
    expect(row is not None, 'Complaint create: row not found')
    if not row:
        return
    expect(int(row['student_id']) == int(i['student']), 'Complaint create: wrong student assigned')
    post(admin_client, f"/complaints/{row['id']}/edit", {
        'subject': title, 'student_id': i['student'], 'category': 'other',
        'priority': 'low', 'description': 'Updated by the smoke test.',
        'admin_response': 'Acknowledged.', 'status': 'resolved',
    }, admin_token, 'Complaint edit (admin)')
    post(admin_client, f"/complaints/{row['id']}/delete", {}, admin_token, 'Complaint delete')
    expect(not query('SELECT id FROM complaints WHERE id=%s', (row['id'],), one=True),
           'Complaint delete: row still present')


def assignment_post_tests(admin_client, faculty_client, admin_token, faculty_token, i):
    title = 'SMOKE Test Assignment'
    cleanup('DELETE FROM assignments WHERE title=%s', (title,))
    data = {
        'title': title, 'description': 'Temporary assignment created by the smoke test.',
        'course_id': i['course'], 'subject_id': i['subject'], 'faculty_id': i['faculty'],
        'semester': '1', 'due_date': '2099-12-31', 'max_marks': '100', 'status': 'published',
    }
    post(faculty_client, '/assignments/add', data, faculty_token, 'Assignment create (faculty)')
    row = query('SELECT * FROM assignments WHERE title=%s ORDER BY id DESC LIMIT 1', (title,), one=True)
    expect(row is not None, 'Assignment create: row not found')
    if row:
        expect(int(row['faculty_id']) == int(i['faculty']),
               'Assignment create: faculty id was not set')
        post(admin_client, f"/assignments/{row['id']}/delete", {}, admin_token,
             'Assignment delete')
        expect(not query('SELECT id FROM assignments WHERE id=%s', (row['id'],), one=True),
               'Assignment delete: row still present')


def user_post_tests(client, token):
    username = 'smoketest'
    cleanup('DELETE FROM users WHERE username=%s', (username,))
    post(client, '/settings/users/add', {
        'username': username, 'full_name': 'Smoke Test User',
        'email': 'smoke.test@example.test', 'phone': '9999999999',
        'role': 'student', 'password': 'SmokeTest@123',
    }, token, 'User create')
    user = query('SELECT * FROM users WHERE username=%s', (username,), one=True)
    expect(user is not None, 'User create: row not found')
    if not user:
        return
    post(client, f"/settings/users/{user['id']}/toggle", {}, token, 'User toggle')
    row = query('SELECT status FROM users WHERE id=%s', (user['id'],), one=True)
    expect(row and row['status'] == 'inactive', 'User toggle: status was not changed')
    post(client, f"/settings/users/{user['id']}/reset", {
        'password': 'NewSmoke@123', 'confirm_password': 'NewSmoke@123',
    }, token, 'User password reset')
    row = query('SELECT must_change_password FROM users WHERE id=%s', (user['id'],), one=True)
    expect(row and int(row['must_change_password']) == 1,
           'User password reset: forced-change flag not set')
    post(client, f"/settings/users/{user['id']}/delete", {}, token, 'User delete')
    expect(not query('SELECT id FROM users WHERE id=%s', (user['id'],), one=True),
           'User delete: row still present')


def settings_post_test(client, token):
    name = query("SELECT setting_value FROM system_settings WHERE setting_key='college_name'",
                 one=True)['setting_value']
    post(client, '/settings/save', {'college_name': name}, token, 'Settings save')


def csv_export_tests(admin, i):
    """Verify BOM, MIME type, headers, row counts and real database values."""
    original_last_name = query('SELECT last_name FROM students WHERE id=%s', (i['student'],),
                               one=True)['last_name']
    unusual = 'Élan, "Quoted"'
    cleanup('UPDATE students SET last_name=%s WHERE id=%s', (unusual, i['student']))
    try:
        cases = [
            ('students', 'students', 'Student ID', 'STU-SMOKE-0001'),
            ('faculty', 'faculty', 'Faculty ID', 'FAC-SMOKE-0001'),
            ('fees', 'payments', 'Receipt', 'RCP-SMOKE-0001'),
        ]
        for kind, table, id_field, expected_id in cases:
            response = admin.get(f'/reports/export/{kind}.csv')
            expect(response.status_code == 200, f'{kind} CSV: HTTP {response.status_code}')
            if response.status_code != 200:
                continue
            expect(response.data.startswith(b'\xef\xbb\xbf'), f'{kind} CSV: missing UTF-8 BOM')
            expect(response.headers.get('Content-Type', '').lower().startswith('text/csv'),
                   f'{kind} CSV: wrong MIME type {response.headers.get("Content-Type")!r}')
            expect(f'{kind}_report.csv' in response.headers.get('Content-Disposition', ''),
                   f'{kind} CSV: wrong download filename')
            reader = csv.DictReader(io.StringIO(response.data.decode('utf-8-sig')))
            expect(reader.fieldnames == CSV_HEADERS[kind],
                   f'{kind} CSV: headers {reader.fieldnames!r}')
            rows = list(reader)
            db_count = query(f'SELECT COUNT(*) AS n FROM {table}', one=True)['n']
            expect(len(rows) == int(db_count),
                   f'{kind} CSV: {len(rows)} rows but database has {db_count}')
            expect(any(row.get(id_field) == expected_id for row in rows),
                   f'{kind} CSV: fixture row {expected_id} missing')
            if kind == 'students':
                named = [row for row in rows if row.get(id_field) == expected_id]
                expect(bool(named) and named[0]['Name'] == f'Smoke {unusual}',
                       'students CSV: comma/quote/Unicode value was not preserved')
    finally:
        cleanup('UPDATE students SET last_name=%s WHERE id=%s',
                (original_last_name, i['student']))


def timetable_display_tests(admin, faculty, student, i):
    admin_html = admin.get('/timetable/?course_id={0}&semester=1&faculty_id={1}'
                           '&day_of_week=Monday'.format(i['course'], i['faculty'])).data.decode('utf-8')
    for text in ('SMOKE-ROOM', 'Smoke Test Subject', 'Smoke Faculty', 'Smoke Test Course',
                 'Smoke Test Department', 'Monday', '09:00', '09:50'):
        expect(text in admin_html, f'Timetable admin view: missing {text!r}')

    empty_html = admin.get('/timetable/?academic_year=SMOKE-NO-MATCH').data.decode('utf-8')
    expect('No timetable records match the selected filters.' in empty_html,
           'Timetable: empty state not shown for a non-matching filter')

    student_html = student.get('/timetable/').data.decode('utf-8')
    expect('SMOKE-ROOM' in student_html and 'Smoke Test Subject' in student_html,
           'Timetable student view: own course slot not displayed')

    faculty_html = faculty.get(f"/timetable/faculty?faculty_id={i['faculty']}").data.decode('utf-8')
    expect('SMOKE-ROOM' in faculty_html and 'Smoke Test Subject' in faculty_html,
           'Timetable faculty view: own schedule not displayed')


def profile_tests(admin, faculty, student, i):
    admin_token = token_from(admin.get('/auth/profile').data)
    expect(admin_token is not None, 'Admin profile: no CSRF token')
    admin_html = admin.get('/auth/profile').data.decode('utf-8')
    expect('admin' in admin_html and i['admin_email'] in admin_html and 'Admin' in admin_html,
           'Admin profile: account details missing')

    new_admin_phone = '+91 120 000 0001'
    post(admin, '/auth/profile', {
        'username': 'admin', 'full_name': i['admin_full_name'],
        'email': i['admin_email'], 'phone': new_admin_phone,
    }, admin_token, 'Admin profile update')
    row = query('SELECT phone FROM users WHERE id=%s', (i['admin'],), one=True)
    expect(row and row['phone'] == new_admin_phone, 'Admin profile: phone not saved in MySQL')
    expect(new_admin_phone in admin.get('/auth/profile').data.decode('utf-8'),
           'Admin profile: updated phone not displayed')
    cleanup('UPDATE users SET phone=%s WHERE id=%s', (i['admin_phone'] or None, i['admin']))

    faculty_token = token_from(faculty.get('/auth/profile').data)
    expect(faculty_token is not None, 'Faculty profile: no CSRF token')
    faculty_html = faculty.get('/auth/profile').data.decode('utf-8')
    expect('Smoke Faculty' in faculty_html and 'FAC-SMOKE-0001' in faculty_html
           and 'Smoke Test Department' in faculty_html,
           'Faculty profile: personnel details missing')

    post(faculty, '/auth/profile', {
        'username': 'smoke_faculty', 'full_name': 'Smoke Faculty Updated',
        'email': 'smoke.faculty@example.test', 'phone': '+91 120 000 0002',
    }, faculty_token, 'Faculty profile update')
    user = query('SELECT full_name, phone FROM users WHERE id=%s', (i['faculty_user'],), one=True)
    person = query('SELECT first_name, last_name, phone FROM faculty WHERE id=%s',
                   (i['faculty'],), one=True)
    expect(user and user['full_name'] == 'Smoke Faculty Updated'
           and user['phone'] == '+91 120 000 0002', 'Faculty profile: user row not updated')
    expect(person and person['first_name'] == 'Smoke'
           and person['last_name'] == 'Faculty Updated'
           and person['phone'] == '+91 120 000 0002',
           'Faculty profile: linked faculty row not updated')
    updated_html = faculty.get('/auth/profile').data.decode('utf-8')
    expect('Smoke Faculty Updated' in updated_html and '+91 120 000 0002' in updated_html,
           'Faculty profile: updated details not displayed')
    cleanup('UPDATE users SET full_name=%s, phone=%s WHERE id=%s',
            ('Smoke Faculty', '+91 120 111 1111', i['faculty_user']))
    cleanup('UPDATE faculty SET first_name=%s, last_name=%s, phone=%s WHERE id=%s',
            ('Smoke', 'Faculty', '+91 120 111 1111', i['faculty']))

    # Missing CSRF token must be rejected.
    global CHECKS
    CHECKS += 1
    response = faculty.post('/auth/profile', data={'username': 'smoke_faculty'})
    if response.status_code != 400:
        FAILURES.append(f'Profile CSRF check: expected HTTP 400, got {response.status_code}')

    # Faculty may only view their own faculty profile.
    CHECKS += 1
    if faculty.get(f"/faculty/{i['faculty2']}").status_code != 403:
        FAILURES.append('Faculty can view another faculty profile')
    CHECKS += 1
    if admin.get(f"/faculty/{i['faculty2']}").status_code != 200:
        FAILURES.append('Admin cannot view a faculty profile')
    CHECKS += 1
    if student.get(f"/faculty/{i['faculty']}").status_code != 403:
        FAILURES.append('Student can view a faculty profile')


def no_demo_artifact_tests(app, admin):
    anonymous = app.test_client()
    login_html = anonymous.get('/auth/login').data.decode('utf-8')
    for marker in ('Demo accounts', 'Admin@123', 'Faculty@123', 'Student@123',
                   'demo-banner', 'demo-tag'):
        expect(marker not in login_html, f'Login page still contains {marker!r}')

    page_html = ''.join(
        admin.get(url).data.decode('utf-8')
        for url in ('/', '/students/', '/faculty/', '/settings/', '/timetable/')
    )
    for marker in ('Demo mode:', 'demo-banner', 'demo-tag', 'Remove demo data',
                   'demo record'):
        expect(marker not in page_html, f'Application page still contains {marker!r}')

    source_markers = ('demo_mode', 'clear_demo', 'seed_demo.py', 'DEMO_MODE',
                      'demo-banner', 'demo-tag', 'demo-grid')
    for path in Path(BASE_DIR).rglob('*'):
        if not path.is_file() or path.suffix not in {'.py', '.html', '.js', '.css', '.md'}:
            continue
        if any(part in {'.venv', '__pycache__', 'backups', 'tests'} for part in path.parts):
            continue
        text = path.read_text(encoding='utf-8', errors='ignore')
        for marker in source_markers:
            expect(marker not in text, f'{path.relative_to(BASE_DIR)} still contains {marker!r}')

    for table in DEMO_FLAG_TABLES:
        count = query(f'SELECT COUNT(*) AS n FROM {table} WHERE is_demo = 1', one=True)['n']
        expect(int(count) == 0, f'{table} still has {count} demo rows')
    setting = query("SELECT setting_value FROM system_settings WHERE setting_key='demo_data_loaded'",
                    one=True)
    expect(setting is None, 'demo_data_loaded setting is still present')


def main():
    global CHECKS
    app = create_app()
    app.config['TESTING'] = True
    fixtures = None
    try:
        with app.app_context():
            fixtures = create_fixtures()
            i = fixtures
            admin = login(app, 'admin', 'Admin@123')
            faculty = login(app, 'smoke_faculty', 'SmokeFaculty@123')
            student = login(app, 'smoke_student', 'SmokeStudent@123')

            suites = [('admin', admin, admin_urls(i)),
                      ('faculty', faculty, faculty_urls(i)),
                      ('student', student, student_urls(i))]
            for label, client, urls in suites:
                for url in urls:
                    check(client, url, label)

            admin_post_tests(admin)
            admin_token = csrf_for(admin)
            faculty_token = csrf_for(faculty)
            student_token = csrf_for(student)

            attendance_post_tests(admin, admin_token, i)
            marks_post_tests(admin, admin_token, i)
            fees_post_tests(admin, student, admin_token, i)
            timetable_post_tests(admin, admin_token, i)
            crud_cycle(admin, admin_token, '/notices', 'notices', 'title',
                       'SMOKE Test Notice', {
                           'title': 'SMOKE Test Notice', 'category': 'general',
                           'audience': 'all',
                           'published_at': datetime.now().strftime('%Y-%m-%dT%H:%M'),
                           'content': 'Temporary notice created by the smoke test.',
                           'status': 'published',
                       })
            crud_cycle(admin, admin_token, '/events', 'events', 'title',
                       'SMOKE Test Event', {
                           'title': 'SMOKE Test Event', 'category': 'academic',
                           'event_date': date.today().isoformat(), 'venue': 'Test Hall',
                           'status': 'scheduled',
                       })
            library_post_tests(admin, admin_token, i)
            complaint_post_tests(admin, student, admin_token, student_token, i)
            assignment_post_tests(admin, faculty, admin_token, faculty_token, i)
            user_post_tests(admin, admin_token)
            settings_post_test(admin, admin_token)

            csv_export_tests(admin, i)
            timetable_display_tests(admin, faculty, student, i)
            profile_tests(admin, faculty, student, i)

            # Role restrictions, including write endpoints.
            CHECKS += 1
            if faculty.get('/settings/').status_code != 403:
                FAILURES.append('Faculty can access admin settings')
            CHECKS += 1
            if student.get('/students/').status_code != 403:
                FAILURES.append('Student can access the student directory')
            CHECKS += 1
            response = faculty.post('/departments/add', data={
                'csrf_token': faculty_token, 'code': 'ZZFAIL', 'name': 'Forbidden',
            })
            if response.status_code != 403:
                FAILURES.append(f'Faculty can create departments: HTTP {response.status_code}')
            cleanup('DELETE FROM departments WHERE code=%s', ('ZZFAIL',))

            no_demo_artifact_tests(app, admin)
    finally:
        with app.app_context():
            cleanup_fixtures(fixtures)

    if FAILURES:
        print(f'SMOKE TEST FAILED: {len(FAILURES)} of {CHECKS} checks failed')
        for failure in FAILURES:
            print(' - ' + failure)
        sys.exit(1)
    print(f'SMOKE TEST PASSED: {CHECKS} checks across admin, faculty and student roles')


if __name__ == '__main__':
    main()
