"""Role-specific dashboards backed entirely by live MySQL queries."""
from datetime import timedelta

from flask import Blueprint, g, redirect, render_template

from ..db import query
from ..decorators import login_required
from ..utils import college_today

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def home():
    role = g.current_user['role']
    if role == 'faculty':
        return faculty_dashboard()
    if role == 'student':
        return student_dashboard()
    return admin_dashboard()


def admin_dashboard():
    today = college_today()
    weekday = today.strftime('%A')
    stats = query(
        'SELECT (SELECT COUNT(*) FROM students WHERE status="active") AS students, '
        '(SELECT COUNT(*) FROM faculty WHERE status="active") AS faculty, '
        '(SELECT COUNT(*) FROM departments) AS departments, '
        '(SELECT COUNT(*) FROM courses) AS courses, '
        '(SELECT COUNT(*) FROM subjects) AS subjects, '
        '(SELECT COALESCE(SUM(amount-paid_amount),0) FROM fees) AS pending_fees', one=True)
    dept_chart = query('SELECT d.name AS label, COUNT(s.id) AS value FROM departments d '
                       'LEFT JOIN students s ON s.department_id=d.id GROUP BY d.id ORDER BY d.name')
    attendance_chart = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        row = query('SELECT ROUND(100*SUM(status="present")/COUNT(*),1) AS pct, COUNT(*) AS total '
                    'FROM attendance WHERE class_date = %s', (day,), one=True)
        attendance_chart.append({'label': day.strftime('%a'), 'value': float(row['pct'] or 0),
                                 'total': int(row['total'] or 0)})
    fee_chart = query('SELECT DATE_FORMAT(payment_date, "%b") AS label, YEAR(payment_date) AS yr, '
                      'MONTH(payment_date) AS mo, SUM(amount) AS value FROM payments '
                      'GROUP BY yr, mo ORDER BY yr, mo LIMIT 8')
    activities = query('SELECT a.action, a.module, a.description, a.created_at, a.user_name '
                       'FROM activities a ORDER BY a.created_at DESC LIMIT 8')
    events = query('SELECT id, title, event_date, venue, category FROM events '
                   'WHERE event_date >= %s ORDER BY event_date LIMIT 5', (today,))
    registrations = query('SELECT s.id, s.student_id, CONCAT(s.first_name," ",s.last_name) AS name, '
                          'c.name AS course_name, s.created_at FROM students s '
                          'LEFT JOIN courses c ON c.id=s.course_id ORDER BY s.created_at DESC LIMIT 6')
    notices = query('SELECT id, title, category, published_at FROM notices '
                    'WHERE status="published" ORDER BY published_at DESC LIMIT 5')

    today_classes = query(
        'SELECT t.id, t.period, t.start_time, t.end_time, t.classroom, t.semester, '
        's.name AS subject_name, s.code AS subject_code, '
        'CONCAT(f.first_name," ",f.last_name) AS faculty_name, '
        'c.name AS course_name, c.code AS course_code '
        'FROM timetables t JOIN subjects s ON s.id=t.subject_id '
        'JOIN faculty f ON f.id=t.faculty_id JOIN courses c ON c.id=t.course_id '
        'WHERE t.day_of_week=%s ORDER BY t.start_time, t.period', (weekday,))
    faculty_today = query('SELECT COUNT(DISTINCT faculty_id) AS n FROM timetables '
                          'WHERE day_of_week=%s', (weekday,), one=True)
    student_today = query(
        'SELECT COUNT(*) AS total, COALESCE(SUM(status="present"),0) AS present, '
        'COALESCE(SUM(status="absent"),0) AS absent, COALESCE(SUM(status="late"),0) AS late '
        'FROM attendance WHERE class_date=%s', (today,), one=True)
    staff_today = query(
        'SELECT COUNT(*) AS total, COALESCE(SUM(status="present"),0) AS present, '
        'COALESCE(SUM(status="absent"),0) AS absent, COALESCE(SUM(status="leave"),0) AS leave_count, '
        'COALESCE(SUM(status="late"),0) AS late FROM faculty_attendance '
        'WHERE attendance_date=%s', (today,), one=True)
    exam_stats = query(
        'SELECT COUNT(*) AS total, COALESCE(SUM(status="pass"),0) AS passed, '
        'COALESCE(SUM(status="fail"),0) AS failed FROM results', one=True)
    exam_stats['pass_pct'] = round(
        100.0 * int(exam_stats['passed'] or 0) / int(exam_stats['total'] or 1), 1)
    exam_stats['fail_pct'] = round(
        100.0 * int(exam_stats['failed'] or 0) / int(exam_stats['total'] or 1), 1)
    library_stats = query(
        'SELECT (SELECT COUNT(*) FROM book_issues WHERE status="issued") AS issued, '
        '(SELECT COUNT(*) FROM book_issues WHERE status="issued" AND due_date < %s) AS overdue',
        (today,), one=True)
    upcoming_exams = query(
        'SELECT id, name, exam_type, start_date, end_date, status FROM examinations '
        'WHERE end_date >= %s ORDER BY start_date LIMIT 5', (today,))
    today_summary = {
        'attendance': query('SELECT COUNT(*) AS n FROM attendance WHERE class_date=%s',
                            (today,), one=True)['n'],
        'payments': query('SELECT COALESCE(SUM(amount),0) AS n FROM payments '
                          'WHERE payment_date=%s', (today,), one=True)['n'],
    }
    return render_template(
        'dashboard/admin.html', stats=stats, dept_chart=dept_chart,
        attendance_chart=attendance_chart, fee_chart=fee_chart,
        activities=activities, events=events, registrations=registrations,
        notices=notices, today=today_summary, today_date=today, weekday=weekday,
        today_classes=today_classes, faculty_today_count=faculty_today['n'],
        student_today=student_today, staff_today=staff_today,
        exam_stats=exam_stats, library_stats=library_stats,
        upcoming_exams=upcoming_exams)


def faculty_dashboard():
    fid = int(g.current_user.get('faculty_id') or 0)
    today = college_today()
    profile = query('SELECT f.*, d.name AS department_name FROM faculty f '
                    'LEFT JOIN departments d ON d.id=f.department_id WHERE f.id=%s',
                    (fid,), one=True)
    subjects = query('SELECT fs.semester, fs.academic_year, s.name AS subject_name, s.code, c.name AS course_name '
                     'FROM faculty_subjects fs JOIN subjects s ON s.id=fs.subject_id '
                     'LEFT JOIN courses c ON c.id=s.course_id WHERE fs.faculty_id=%s '
                     'ORDER BY fs.academic_year DESC, s.name', (fid,))
    courses = query('SELECT DISTINCT c.id, c.name, c.code FROM faculty_subjects fs '
                    'JOIN subjects s ON s.id=fs.subject_id JOIN courses c ON c.id=s.course_id '
                    'WHERE fs.faculty_id=%s ORDER BY c.name', (fid,))
    schedule = query('SELECT t.day_of_week, t.period, t.start_time, t.end_time, s.name AS subject_name, '
                     't.classroom, c.name AS course_name, t.semester FROM timetables t '
                     'JOIN subjects s ON s.id=t.subject_id JOIN courses c ON c.id=t.course_id '
                     'WHERE t.faculty_id=%s ORDER BY FIELD(t.day_of_week,"Monday","Tuesday","Wednesday",'
                     '"Thursday","Friday","Saturday"), t.period', (fid,))
    classes_today = [r for r in schedule if r['day_of_week'] == today.strftime('%A')]
    class_attendance = query(
        'SELECT COUNT(*) AS total, COALESCE(SUM(status="present"),0) AS present, '
        'COALESCE(SUM(status="absent"),0) AS absent, COALESCE(SUM(status="late"),0) AS late '
        'FROM attendance WHERE faculty_id=%s', (fid,), one=True)
    stats = {
        'subjects': len(subjects),
        'sessions': len(schedule),
        'students': query('SELECT COUNT(DISTINCT student_id) AS n FROM attendance WHERE faculty_id=%s', (fid,), one=True)['n'],
        'classes_today': len(classes_today),
        'courses': len(courses),
    }
    notices = query('SELECT id, title, category, published_at FROM notices WHERE status="published" '
                    "AND audience IN ('all','faculty') ORDER BY published_at DESC LIMIT 5")
    events = query('SELECT id, title, event_date, venue FROM events WHERE event_date >= %s '
                   'ORDER BY event_date LIMIT 4', (today,))
    low_attendance = query('SELECT s.student_id, CONCAT(s.first_name," ",s.last_name) AS name, '
                           'ROUND(100*SUM(a.status="present")/COUNT(a.id),1) AS pct '
                           'FROM attendance a JOIN students s ON s.id=a.student_id '
                           'WHERE a.faculty_id=%s GROUP BY s.id HAVING pct < 75 ORDER BY pct LIMIT 5', (fid,))
    upcoming_exams = query(
        'SELECT DISTINCT e.id, e.name, e.exam_type, e.start_date, e.end_date, e.status '
        'FROM examinations e JOIN exam_subjects es ON es.exam_id=e.id '
        'JOIN faculty_subjects fs ON fs.subject_id=es.subject_id '
        'WHERE fs.faculty_id=%s AND e.end_date >= %s ORDER BY e.start_date LIMIT 5',
        (fid, today))
    assignments = query('SELECT id, title, due_date, status FROM assignments '
                        'WHERE faculty_id=%s ORDER BY due_date DESC LIMIT 5', (fid,))
    return render_template(
        'dashboard/faculty.html', stats=stats, subjects=subjects, courses=courses,
        profile=profile, schedule=schedule, classes_today=classes_today, notices=notices,
        events=events, low_attendance=low_attendance, class_attendance=class_attendance,
        upcoming_exams=upcoming_exams, assignments=assignments)


def student_dashboard():
    sid = int(g.current_user.get('student_id') or 0)
    today = college_today()
    student = query('SELECT s.*, CONCAT(s.first_name," ",s.last_name) AS name, '
                    'd.name AS department_name, c.name AS course_name FROM students s '
                    'LEFT JOIN departments d ON d.id=s.department_id LEFT JOIN courses c ON c.id=s.course_id '
                    'WHERE s.id=%s', (sid,), one=True)
    if not student:
        return render_template('errors/403.html'), 403
    attendance = query('SELECT COUNT(*) AS classes, SUM(status="present") AS present, '
                       'SUM(status="absent") AS absent, SUM(status="late") AS late '
                       'FROM attendance WHERE student_id=%s', (sid,), one=True)
    pct = round(100 * int(attendance['present'] or 0) / int(attendance['classes'] or 1), 1)
    fees = query('SELECT COALESCE(SUM(amount),0) AS billed, COALESCE(SUM(paid_amount),0) AS paid, '
                 'COALESCE(SUM(amount-paid_amount),0) AS balance FROM fees WHERE student_id=%s', (sid,), one=True)
    results = query('SELECT r.examination_id, e.name AS exam_name, ROUND(AVG(r.percentage),2) AS pct, '
                    'SUM(r.status="pass") AS passed, COUNT(*) AS subjects FROM results r '
                    'JOIN examinations e ON e.id=r.examination_id WHERE r.student_id=%s '
                    'GROUP BY r.examination_id, e.name ORDER BY e.start_date DESC LIMIT 4', (sid,))
    result_rows = query(
        'SELECT r.*, e.name AS exam_name, e.exam_type, e.start_date, s.name AS subject_name, '
        's.code AS subject_code FROM results r '
        'JOIN examinations e ON e.id=r.examination_id JOIN subjects s ON s.id=r.subject_id '
        'WHERE r.student_id=%s ORDER BY e.start_date DESC, s.name', (sid,))
    latest_exam = result_rows[0] if result_rows else None
    latest_results = []
    overall_pct = 0.0
    overall_status = None
    if latest_exam:
        latest_results = [row for row in result_rows
                          if row['examination_id'] == latest_exam['examination_id']]
        total_marks = sum(float(row['total_marks'] or 0) for row in latest_results)
        max_marks = sum(float(row['max_marks'] or 0) for row in latest_results)
        overall_pct = round(100 * total_marks / max_marks, 2) if max_marks else 0.0
        overall_status = ('pass' if all(row['status'] == 'pass' for row in latest_results)
                          else 'fail')
    timetable = query('SELECT t.day_of_week, t.period, t.start_time, t.end_time, s.name AS subject_name, '
                      'CONCAT(f.first_name," ",f.last_name) AS faculty_name, t.classroom FROM timetables t '
                      'JOIN subjects s ON s.id=t.subject_id JOIN faculty f ON f.id=t.faculty_id '
                      'WHERE t.course_id=%s AND t.semester=%s ORDER BY '
                      'FIELD(t.day_of_week,"Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"), t.period',
                      (student['course_id'], student['semester']))
    notices = query('SELECT id, title, category, published_at FROM notices WHERE status="published" '
                    "AND audience IN ('all','students') ORDER BY published_at DESC LIMIT 5")
    events = query('SELECT id, title, event_date, venue FROM events WHERE event_date >= %s '
                   'ORDER BY event_date LIMIT 4', (today,))
    books = query('SELECT b.title, i.due_date, i.status FROM book_issues i JOIN library_books b ON b.id=i.book_id '
                  'WHERE i.student_id=%s AND i.status="issued" ORDER BY i.due_date LIMIT 4', (sid,))
    upcoming_exams = query(
        'SELECT id, name, exam_type, start_date, end_date, status FROM examinations '
        'WHERE course_id=%s AND semester=%s AND end_date >= %s ORDER BY start_date LIMIT 5',
        (student['course_id'], student['semester'], today))
    return render_template(
        'dashboard/student.html', student=student, attendance=attendance,
        attendance_pct=pct, fees=fees, results=results, result_rows=result_rows,
        latest_exam=latest_exam, latest_results=latest_results,
        overall_pct=overall_pct, overall_status=overall_status,
        timetable=timetable, notices=notices, events=events, books=books,
        upcoming_exams=upcoming_exams, today=today)
