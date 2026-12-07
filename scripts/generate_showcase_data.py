#!/usr/bin/env python3
"""Generate idempotent academic showcase records in the existing college ERP.

The script only inserts new rows; it never updates or deletes official records.
Every generated row is tagged through the ``data_source`` column with a batch
value such as ``showcase-202611``. Official rows keep the default ``official``
value, so the generated batch can be removed safely with ``--rollback``.

Generated data:
  * student attendance for the previous calendar month (working days only)
  * faculty attendance for the previous calendar month
  * mid-term and internal examinations with subject-wise results
  * library issues covering every active student

Dates are derived from the current date in the Asia/Kolkata timezone. Random
values are seeded from stable hashes, so re-running the script produces the
same records and never duplicates them.

Usage (from the project root):
    .venv\\Scripts\\python.exe scripts\\generate_showcase_data.py
    .venv\\Scripts\\python.exe scripts\\generate_showcase_data.py --rollback
    .venv\\Scripts\\python.exe scripts\\generate_showcase_data.py --tag showcase-202611
"""
import argparse
import calendar
import hashlib
import json
import os
import random
import sys
from datetime import date, datetime, time, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import mysql.connector  # noqa: E402

from app.config import Config  # noqa: E402
from app.utils import calculate_result, college_now, college_today  # noqa: E402

BATCH_PREFIX = 'showcase'
FULL_MARKS = 100

# Per-student academic profiles. Keys are the internal student ids that exist in
# the seeded database. Unknown students fall back to a deterministic profile, so
# the script still works if the roster changes.
RESULT_PROFILES = {
    13: {'avg': 92, 'full_subject': 22, 'fails': set()},
    14: {'avg': 78, 'full_subject': None, 'fails': set()},
    15: {'avg': 85, 'full_subject': None, 'fails': set()},
    16: {'avg': 70, 'full_subject': None, 'fails': set()},
    17: {'avg': 90, 'full_subject': 19, 'fails': set()},
    18: {'avg': 48, 'full_subject': None, 'fails': {20}},
    19: {'avg': 82, 'full_subject': None, 'fails': set()},
    20: {'avg': 36, 'full_subject': None, 'fails': {19, 20, 21, 22}},
    21: {'avg': 94, 'full_subject': 27, 'fails': set()},
    22: {'avg': 72, 'full_subject': None, 'fails': set()},
    23: {'avg': 45, 'full_subject': None, 'fails': {32}},
    24: {'avg': 68, 'full_subject': None, 'fails': {34}},
}


# ---------------------------------------------------------------------------
# Deterministic randomness
# ---------------------------------------------------------------------------
def _seed(*parts):
    text = '::'.join(str(part) for part in parts)
    return int(hashlib.sha256(text.encode('utf-8')).hexdigest()[:16], 16)


def _fraction(*parts):
    return _seed(*parts) / float(0xFFFFFFFFFFFFFFFF)


def _rng(*parts):
    return random.Random(_seed(*parts))


def attendance_profile(student_id):
    """Return (present probability, late probability) for a student."""
    h = _seed('attendance-profile', student_id)
    tier = h % 12
    if tier == 0:
        present = 0.56
    elif tier == 1:
        present = 0.63
    elif tier in (2, 3):
        present = 0.70 + ((h >> 4) % 5) / 100.0
    else:
        present = 0.80 + ((h >> 8) % 15) / 100.0
    late = 0.04 + ((h >> 16) % 7) / 100.0
    # Nudge the present rate upward so the monthly absence rate stays in a
    # realistic 10-14% band for a healthy class, while keeping a few genuine
    # low-attendance students for the alert views.
    present = min(0.97, present + 0.04)
    if present + late > 0.99:
        late = max(0.0, 0.99 - present)
    return present, late


def faculty_attendance_profile(faculty_id):
    h = _seed('faculty-attendance-profile', faculty_id)
    present = 0.84 + (h % 12) / 100.0
    late = 0.03 + ((h >> 8) % 5) / 100.0
    return present, late


def result_profile(student_id):
    profile = RESULT_PROFILES.get(student_id)
    if profile:
        return profile
    h = _seed('result-profile', student_id)
    return {'avg': 55 + (h % 36), 'full_subject': None, 'fails': set()}


def attendance_status(student_id, subject_id, on_date):
    present, late = attendance_profile(student_id)
    draw = _fraction('attendance', student_id, subject_id, on_date.isoformat())
    if draw < present:
        return 'present'
    if draw < present + late:
        return 'late'
    return 'absent'


def faculty_attendance_status(faculty_id, on_date):
    present, late = faculty_attendance_profile(faculty_id)
    draw = _fraction('faculty-attendance', faculty_id, on_date.isoformat())
    if draw < present:
        return 'present'
    if draw < present + late:
        return 'late'
    return 'absent'


# ---------------------------------------------------------------------------
# Dates
# ---------------------------------------------------------------------------
def previous_month(today):
    first_this_month = today.replace(day=1)
    last_previous = first_this_month - timedelta(days=1)
    return last_previous.replace(day=1), last_previous


def date_range(first, last):
    current = first
    while current <= last:
        yield current
        current += timedelta(days=1)


def working_days(first, last, holidays):
    days = []
    for day in date_range(first, last):
        if day.weekday() == 6:  # Sunday
            continue
        if day in holidays:
            continue
        days.append(day)
    return days


def nth_working_day(days, index):
    if not days:
        return None
    return days[max(0, min(index, len(days) - 1))]


# ---------------------------------------------------------------------------
# Database wrapper
# ---------------------------------------------------------------------------
class Database:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE,
            charset=Config.MYSQL_CHARSET,
            autocommit=False,
        )

    def fetchall(self, sql, params=()):
        cursor = self.conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, params)
            return cursor.fetchall()
        finally:
            cursor.close()

    def fetchone(self, sql, params=()):
        rows = self.fetchall(sql, params)
        return rows[0] if rows else None

    def execute(self, sql, params=()):
        cursor = self.conn.cursor()
        try:
            cursor.execute(sql, params)
            return cursor.lastrowid, cursor.rowcount
        finally:
            cursor.close()

    def executemany(self, sql, rows):
        if not rows:
            return 0
        cursor = self.conn.cursor()
        try:
            cursor.executemany(sql, rows)
            return cursor.rowcount
        finally:
            cursor.close()

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def close(self):
        self.conn.close()


# ---------------------------------------------------------------------------
# Context loading
# ---------------------------------------------------------------------------
def load_context(db):
    today = college_today()
    first_previous, last_previous = previous_month(today)
    tag = f'{BATCH_PREFIX}-{first_previous.strftime("%Y%m")}'
    holidays = set()
    for row in db.fetchall(
            'SELECT event_date FROM events WHERE category = %s AND event_date BETWEEN %s AND %s',
            ('holiday', first_previous, last_previous)):
        holidays.add(row['event_date'])
    days = working_days(first_previous, last_previous, holidays)
    setting = db.fetchone('SELECT setting_value FROM system_settings WHERE setting_key = %s',
                          ('academic_year',))
    academic_year = setting['setting_value'] if setting else '2026-27'
    students = db.fetchall(
        'SELECT id, student_id, first_name, last_name, course_id, semester, admission_date, status '
        'FROM students WHERE status = %s ORDER BY id', ('active',))
    faculty = db.fetchall(
        'SELECT id, faculty_id, first_name, last_name, join_date, user_id, status '
        'FROM faculty WHERE status = %s ORDER BY id', ('active',))
    subjects = db.fetchall(
        'SELECT id, code, name, course_id, semester, subject_type FROM subjects '
        'ORDER BY course_id, semester, id')
    subject_faculty = {row['subject_id']: row['faculty_id'] for row in db.fetchall(
        'SELECT subject_id, faculty_id FROM faculty_subjects')}
    timetable = {}
    for row in db.fetchall(
            'SELECT course_id, semester, day_of_week, period, subject_id, faculty_id '
            'FROM timetables ORDER BY course_id, semester, period, id'):
        key = (row['course_id'], row['semester'])
        timetable.setdefault(key, {}).setdefault(row['day_of_week'], []).append(row)
    subjects_by_group = {}
    for row in subjects:
        subjects_by_group.setdefault((row['course_id'], row['semester']), []).append(row)
    admin = db.fetchone(
        "SELECT id FROM users WHERE role = 'admin' AND status = 'active' ORDER BY id LIMIT 1")
    return {
        'today': today,
        'first_previous': first_previous,
        'last_previous': last_previous,
        'tag': tag,
        'holidays': holidays,
        'working_days': days,
        'academic_year': academic_year,
        'students': students,
        'faculty': faculty,
        'subjects': subjects,
        'subjects_by_group': subjects_by_group,
        'subject_faculty': subject_faculty,
        'timetable': timetable,
        'faculty_users': {row['id']: row.get('user_id') for row in faculty},
        'admin_user_id': admin['id'] if admin else None,
    }


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------
def generate_student_attendance(db, ctx):
    records = []
    for student in ctx['students']:
        admission = student.get('admission_date')
        if isinstance(admission, datetime):
            admission = admission.date()
        for day in ctx['working_days']:
            if admission and day < admission:
                continue
            group = (student['course_id'], student['semester'])
            day_slots = ctx['timetable'].get(group, {}).get(day.strftime('%A'))
            if day_slots:
                day_subjects = {}
                for slot in day_slots:
                    day_subjects.setdefault(slot['subject_id'], slot['faculty_id'])
            else:
                day_subjects = {}
                for subject in ctx['subjects_by_group'].get(group, []):
                    day_subjects[subject['id']] = ctx['subject_faculty'].get(subject['id'])
            for subject_id, faculty_id in day_subjects.items():
                status = attendance_status(student['id'], subject_id, day)
                marked_by = ctx['faculty_users'].get(faculty_id)
                records.append((student['id'], subject_id, faculty_id, day, status,
                                marked_by, ctx['tag']))
    db.executemany(
        'INSERT IGNORE INTO attendance '
        '(student_id, subject_id, faculty_id, class_date, status, marked_by, data_source) '
        'VALUES (%s,%s,%s,%s,%s,%s,%s)', records)
    return len(records)


def generate_faculty_attendance(db, ctx):
    records = []
    for member in ctx['faculty']:
        joined = member.get('join_date')
        if isinstance(joined, datetime):
            joined = joined.date()
        for day in ctx['working_days']:
            if joined and day < joined:
                continue
            status = faculty_attendance_status(member['id'], day)
            records.append((member['id'], day, status, ctx['admin_user_id'], ctx['tag']))
    db.executemany(
        'INSERT IGNORE INTO faculty_attendance '
        '(faculty_id, attendance_date, status, marked_by, data_source) '
        'VALUES (%s,%s,%s,%s,%s)', records)
    return len(records)


def _exam_window(ctx, start_ratio, end_ratio):
    days = ctx['working_days']
    if not days:
        return ctx['first_previous'], ctx['last_previous']
    start = nth_working_day(days, int(len(days) * start_ratio))
    end = nth_working_day(days, int(len(days) * end_ratio))
    if end < start:
        start, end = end, start
    return start, end


def _subject_exam_dates(days, start, end, count):
    window = [day for day in days if start <= day <= end]
    if not window:
        window = [start]
    return [window[index % len(window)] for index in range(count)]


def generate_examinations(db, ctx):
    groups = {}
    for student in ctx['students']:
        groups.setdefault((student['course_id'], student['semester']), []).append(student)

    month_name = calendar.month_name[ctx['first_previous'].month]
    year = ctx['first_previous'].year
    exam_specs = [
        ('midterm', f'Mid Term Examination - {month_name} {year}', 0.45, 0.55),
        ('internal', f'Internal Assessment - {month_name} {year}', 0.68, 0.82),
    ]

    exams_created = 0
    subjects_created = 0
    results_created = 0

    for (course_id, semester), students in sorted(groups.items()):
        group_subjects = ctx['subjects_by_group'].get((course_id, semester), [])
        if not group_subjects:
            continue
        for exam_type, name, start_ratio, end_ratio in exam_specs:
            start, end = _exam_window(ctx, start_ratio, end_ratio)
            existing = db.fetchone(
                'SELECT id FROM examinations WHERE name = %s AND course_id = %s '
                'AND semester = %s AND exam_type = %s AND academic_year = %s '
                'AND data_source = %s',
                (name, course_id, semester, exam_type, ctx['academic_year'], ctx['tag']))
            if existing:
                exam_id = existing['id']
            else:
                exam_id, _ = db.execute(
                    'INSERT INTO examinations '
                    '(name, exam_type, course_id, semester, academic_year, start_date, '
                    'end_date, description, status, data_source) '
                    'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                    (name, exam_type, course_id, semester, ctx['academic_year'], start,
                     end, f'Consolidated {exam_type} assessment for {month_name} {year}.',
                     'published', ctx['tag']))
                exams_created += 1

            exam_dates = _subject_exam_dates(
                ctx['working_days'], start, end, len(group_subjects))
            subject_rows = []
            for index, subject in enumerate(group_subjects):
                subject_rows.append((exam_id, subject['id'], exam_dates[index],
                                     '09:00:00', '12:00:00', FULL_MARKS, ctx['tag']))
            db.executemany(
                'INSERT IGNORE INTO exam_subjects '
                '(exam_id, subject_id, exam_date, start_time, end_time, max_marks, data_source) '
                'VALUES (%s,%s,%s,%s,%s,%s,%s)', subject_rows)
            subjects_created += len(subject_rows)

            published = datetime.combine(end, time(18, 0, 0))
            now = college_now()
            if published > now:
                published = now

            result_rows = []
            for student in students:
                profile = result_profile(student['id'])
                for subject in group_subjects:
                    target = profile['avg'] + _rng(
                        'result-noise', student['id'], subject['id'], exam_type).randint(-8, 8)
                    if subject['id'] in profile['fails']:
                        target = _rng('result-fail', student['id'], subject['id'],
                                      exam_type).randint(20, 38)
                    elif subject['id'] == profile.get('full_subject'):
                        target = FULL_MARKS
                    target = max(0, min(FULL_MARKS, int(round(target))))
                    internal = int(round(target * 0.4))
                    external = target - internal
                    outcome = calculate_result(internal, external, FULL_MARKS)
                    result_rows.append((
                        student['id'], subject['id'], exam_id, internal, external,
                        outcome['total_marks'], FULL_MARKS, outcome['percentage'],
                        outcome['grade'], outcome['status'], published, ctx['tag']))
            db.executemany(
                'INSERT IGNORE INTO results '
                '(student_id, subject_id, examination_id, internal_marks, external_marks, '
                'total_marks, max_marks, percentage, grade, status, published_at, data_source) '
                'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)', result_rows)
            results_created += len(result_rows)

    return exams_created, subjects_created, results_created


def generate_library_issues(db, ctx):
    existing = db.fetchone(
        'SELECT COUNT(*) AS n FROM book_issues WHERE data_source = %s', (ctx['tag'],))
    if existing and existing['n']:
        return 0

    books = db.fetchall(
        'SELECT id, title, quantity, available FROM library_books ORDER BY id')
    if not books:
        return 0
    active_by_book = {row['book_id']: row['n'] for row in db.fetchall(
        "SELECT book_id, COUNT(*) AS n FROM book_issues WHERE status = 'issued' GROUP BY book_id")}
    active_by_student = {row['student_id']: row['n'] for row in db.fetchall(
        "SELECT student_id, COUNT(*) AS n FROM book_issues WHERE status = 'issued' GROUP BY student_id")}
    existing_keys = {
        (row['student_id'], row['book_id'], row['issue_date'])
        for row in db.fetchall('SELECT student_id, book_id, issue_date FROM book_issues')
    }
    capacity = {book['id']: max(0, int(book['quantity']) - active_by_book.get(book['id'], 0))
                for book in books}
    active_books = {}
    for row in db.fetchall(
            "SELECT student_id, book_id FROM book_issues WHERE status = 'issued'"):
        active_books.setdefault(row['student_id'], set()).add(row['book_id'])

    students = list(ctx['students'])
    second_count = max(1, int(round(len(students) * 0.30)))
    ranked = sorted(students, key=lambda student: _seed('second-book', student['id']))
    second_ids = {student['id'] for student in ranked[:second_count]}

    planned = []
    for student in students:
        sequence = 2 if student['id'] in second_ids else 1
        has_active = active_by_student.get(student['id'], 0) > 0
        for seq in range(sequence):
            if seq == 0:
                if has_active:
                    status = ('returned'
                              if _seed('first-issue-status', student['id']) % 2 == 0
                              else 'issued')
                else:
                    status = 'issued'
            else:
                status = 'returned'
            planned.append({'student': student, 'seq': seq, 'status': status})

    rows = []
    for item in planned:
        student = item['student']
        status = item['status']
        blocked = active_books.get(student['id'], set())
        choices = [book for book in books
                   if int(book['quantity']) > 0 and book['id'] not in blocked]
        if status == 'issued':
            choices = [book for book in choices if capacity.get(book['id'], 0) > 0]
        if not choices:
            choices = [book for book in books if int(book['quantity']) > 0]
        if not choices:
            continue
        choices.sort(key=lambda book: _seed('book-pick', student['id'], item['seq'], book['id']))
        book = choices[0]
        if status == 'issued':
            capacity[book['id']] = capacity.get(book['id'], 0) - 1
            active_books.setdefault(student['id'], set()).add(book['id'])

        pick = _seed('issue-date', student['id'], item['seq'])
        issue_date = ctx['working_days'][pick % len(ctx['working_days'])]
        due_date = issue_date + timedelta(days=14)
        if status == 'returned':
            return_date = issue_date + timedelta(
                days=_rng('return-date', student['id'], item['seq']).randint(5, 20))
            if return_date > ctx['today']:
                return_date = ctx['today']
            if return_date < issue_date:
                return_date = issue_date
            days_late = max(0, (return_date - due_date).days)
            fine = days_late * 5
        else:
            return_date = None
            fine = 0
        key = (student['id'], book['id'], issue_date)
        if key in existing_keys:
            continue
        existing_keys.add(key)
        rows.append((book['id'], student['id'], issue_date, due_date, return_date, fine,
                     status, ctx['admin_user_id'], ctx['tag']))

    db.executemany(
        'INSERT INTO book_issues '
        '(book_id, student_id, issue_date, due_date, return_date, fine_amount, status, '
        'issued_by, data_source) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)', rows)
    recompute_availability(db)
    return len(rows)


def recompute_availability(db):
    db.execute(
        'UPDATE library_books b SET b.available = GREATEST(0, b.quantity - '
        '(SELECT COUNT(*) FROM book_issues i WHERE i.book_id = b.id AND i.status = %s))',
        ('issued',))


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
def _distribution(rows):
    total = sum(int(row['n']) for row in rows)
    result = {}
    for row in rows:
        count = int(row['n'])
        result[row['status']] = {
            'count': count,
            'percentage': round(count * 100.0 / total, 1) if total else 0.0,
        }
    result['total'] = total
    return result


def build_report(db, ctx, started_at):
    tag = ctx['tag']
    student_attendance = _distribution(db.fetchall(
        'SELECT status, COUNT(*) AS n FROM attendance WHERE data_source = %s GROUP BY status',
        (tag,)))
    faculty_attendance = _distribution(db.fetchall(
        'SELECT status, COUNT(*) AS n FROM faculty_attendance WHERE data_source = %s GROUP BY status',
        (tag,)))
    exam_count = db.fetchone(
        'SELECT COUNT(*) AS n FROM examinations WHERE data_source = %s', (tag,))['n']
    exam_subject_count = db.fetchone(
        'SELECT COUNT(*) AS n FROM exam_subjects WHERE data_source = %s', (tag,))['n']
    result_stats = db.fetchone(
        "SELECT COUNT(*) AS total, COALESCE(SUM(status = 'pass'),0) AS passed, "
        "COALESCE(SUM(status = 'fail'),0) AS failed FROM results WHERE data_source = %s",
        (tag,))
    attempts = db.fetchall(
        'SELECT student_id, examination_id, COUNT(*) AS subjects, '
        "SUM(status = 'fail') AS fails FROM results WHERE data_source = %s "
        'GROUP BY student_id, examination_id', (tag,))
    students_with_results = {row['student_id'] for row in attempts}
    students_with_fail = {row['student_id'] for row in attempts if int(row['fails'] or 0) > 0}
    full_marks = db.fetchone(
        'SELECT COUNT(DISTINCT student_id) AS n FROM results '
        'WHERE data_source = %s AND percentage >= %s', (tag, FULL_MARKS))['n']

    issue_rows = db.fetchall(
        "SELECT student_id, COUNT(*) AS n, SUM(status = 'issued') AS active "
        'FROM book_issues WHERE data_source = %s GROUP BY student_id', (tag,))
    one_book = sum(1 for row in issue_rows if int(row['n']) == 1)
    two_books = sum(1 for row in issue_rows if int(row['n']) >= 2)
    generated_issues = sum(int(row['n']) for row in issue_rows)
    generated_active = sum(int(row['active'] or 0) for row in issue_rows)
    library_totals = db.fetchone(
        'SELECT COUNT(*) AS titles, COALESCE(SUM(quantity),0) AS copies, '
        'COALESCE(SUM(available),0) AS available, '
        'COALESCE(SUM(available = 0),0) AS unavailable FROM library_books')
    issued_total = db.fetchone(
        "SELECT COUNT(*) AS n FROM book_issues WHERE status = 'issued'")['n']
    overdue_total = db.fetchone(
        "SELECT COUNT(*) AS n FROM book_issues WHERE status = 'issued' AND due_date < %s",
        (ctx['today'],))['n']
    weekday = ctx['today'].strftime('%A')
    timetable_today = db.fetchone(
        'SELECT COUNT(*) AS n FROM timetables WHERE day_of_week = %s', (weekday,))['n']
    faculty_today = db.fetchone(
        'SELECT COUNT(DISTINCT faculty_id) AS n FROM timetables WHERE day_of_week = %s',
        (weekday,))['n']

    return {
        'generated_at': college_now().isoformat(sep=' '),
        'timezone': 'Asia/Kolkata',
        'batch_tag': tag,
        'previous_month': {
            'first': ctx['first_previous'].isoformat(),
            'last': ctx['last_previous'].isoformat(),
            'working_days': len(ctx['working_days']),
        },
        'students_processed': len(ctx['students']),
        'faculty_processed': len(ctx['faculty']),
        'student_attendance': student_attendance,
        'faculty_attendance': faculty_attendance,
        'examinations': {
            'exams_created': int(exam_count),
            'exam_subjects': int(exam_subject_count),
            'results_generated': int(result_stats['total']),
            'subject_results_passed': int(result_stats['passed']),
            'subject_results_failed': int(result_stats['failed']),
            'exam_attempts': len(attempts),
            'exam_attempts_passed': sum(1 for row in attempts if int(row['fails'] or 0) == 0),
            'exam_attempts_failed': sum(1 for row in attempts if int(row['fails'] or 0) > 0),
            'students_with_results': len(students_with_results),
            'students_all_passed': len(students_with_results - students_with_fail),
            'students_with_any_fail': len(students_with_fail),
            'students_with_full_marks': int(full_marks),
        },
        'library': {
            'generated_issues': generated_issues,
            'generated_active': generated_active,
            'generated_returned': generated_issues - generated_active,
            'students_with_one_book': one_book,
            'students_with_two_books': two_books,
            'total_titles': int(library_totals['titles']),
            'total_copies': int(library_totals['copies']),
            'available_copies': int(library_totals['available']),
            'unavailable_copies': int(library_totals['copies']) - int(library_totals['available']),
            'unavailable_titles': int(library_totals['unavailable']),
            'active_issues_total': int(issued_total),
            'overdue_issues_total': int(overdue_total),
        },
        'today': {
            'date': ctx['today'].isoformat(),
            'weekday': weekday,
            'timetable_records': int(timetable_today),
            'faculty_with_schedule': int(faculty_today),
        },
        'duration_seconds': round((college_now() - started_at).total_seconds(), 2),
    }


# ---------------------------------------------------------------------------
# Rollback
# ---------------------------------------------------------------------------
def rollback(db, tag):
    deleted = {}
    for table in ('results', 'exam_subjects', 'examinations', 'book_issues',
                  'attendance', 'faculty_attendance'):
        _, count = db.execute(f'DELETE FROM {table} WHERE data_source = %s', (tag,))
        deleted[table] = count
    recompute_availability(db)
    db.commit()
    return deleted


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def resolve_tag(args):
    if args.tag:
        return args.tag
    if args.month:
        return f'{BATCH_PREFIX}-{args.month.replace("-", "")}'
    today = college_today()
    first_previous, _ = previous_month(today)
    return f'{BATCH_PREFIX}-{first_previous.strftime("%Y%m")}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rollback', action='store_true',
                        help='delete records belonging to the batch tag')
    parser.add_argument('--tag', help='explicit batch tag (default: previous month)')
    parser.add_argument('--month', help='previous month override as YYYY-MM')
    parser.add_argument('--report', help='path for the JSON report')
    args = parser.parse_args()

    started_at = college_now()
    db = Database()
    tag = resolve_tag(args)
    try:
        if args.rollback:
            deleted = rollback(db, tag)
            payload = {'batch_tag': tag, 'rolled_back': deleted,
                       'generated_at': college_now().isoformat(sep=' ')}
            print(json.dumps(payload, indent=2))
            return

        ctx = load_context(db)
        ctx['tag'] = tag
        generate_student_attendance(db, ctx)
        generate_faculty_attendance(db, ctx)
        generate_examinations(db, ctx)
        generate_library_issues(db, ctx)
        db.commit()

        report = build_report(db, ctx, started_at)
        default_name = f'showcase_generation_report_{tag}_{college_now():%Y%m%d_%H%M%S}.json'
        report_path = args.report or os.path.join(BASE_DIR, 'backups', default_name)
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        with open(report_path, 'w', encoding='utf-8') as handle:
            json.dump(report, handle, indent=2)
        print(json.dumps(report, indent=2))
        print(f'\nReport written to {report_path}')
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == '__main__':
    main()
