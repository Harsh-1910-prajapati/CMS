"""Administrative and academic reports (all figures read from MySQL)."""
import calendar
import csv
import io
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from flask import (Blueprint, Response, flash, g, redirect, render_template,
                   request, url_for)

from ..db import query
from ..decorators import staff_required
from ..utils import college_today

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


def _previous_month(today):
    """Return the first and last day of the calendar month before ``today``."""
    first_this_month = today.replace(day=1)
    last_previous = first_this_month - timedelta(days=1)
    return last_previous.replace(day=1), last_previous


def _report_period():
    """Resolve the reporting month, defaulting to the previous calendar month.

    The generated academic showcase covers the previous calendar month, so the
    attendance reports open on the most recent complete month instead of an
    empty current month. An explicit ``month``/``year`` query string always
    wins, which keeps the existing filtering behaviour intact.
    """
    previous_first, _ = _previous_month(college_today())
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    if not month or not year:
        month, year = previous_first.month, previous_first.year
    return year, month


def _period_context(year, month):
    return {
        'month': month,
        'year': year,
        'period_label': f'{calendar.month_name[month]} {year}',
    }

# Each export has an explicit, ordered column map. Rows returned by query()
# are dictionaries, so values must be written by key rather than handing the
# dictionaries directly to csv.writer (which used to write the keys only).
EXPORT_FORMATS = {
    'students': {
        'filename': 'students_report.csv',
        'columns': [
            ('student_id', 'Student ID'), ('name', 'Name'), ('email', 'Email'),
            ('phone', 'Phone'), ('department_name', 'Department'),
            ('course_name', 'Course'), ('semester', 'Semester'), ('status', 'Status'),
        ],
        'sql': (
            'SELECT s.student_id AS student_id, '
            'CONCAT(s.first_name, " ", s.last_name) AS name, '
            's.email AS email, s.phone AS phone, d.name AS department_name, '
            'c.name AS course_name, s.semester AS semester, s.status AS status '
            'FROM students s '
            'LEFT JOIN departments d ON d.id = s.department_id '
            'LEFT JOIN courses c ON c.id = s.course_id '
            'ORDER BY s.student_id'
        ),
    },
    'faculty': {
        'filename': 'faculty_report.csv',
        'columns': [
            ('faculty_id', 'Faculty ID'), ('name', 'Name'), ('email', 'Email'),
            ('phone', 'Phone'), ('department_name', 'Department'),
            ('designation', 'Designation'), ('qualification', 'Qualification'),
        ],
        'sql': (
            'SELECT f.faculty_id AS faculty_id, '
            'CONCAT(f.first_name, " ", f.last_name) AS name, '
            'f.email AS email, f.phone AS phone, d.name AS department_name, '
            'f.designation AS designation, f.qualification AS qualification '
            'FROM faculty f '
            'LEFT JOIN departments d ON d.id = f.department_id '
            'ORDER BY f.faculty_id'
        ),
    },
    'fees': {
        'filename': 'fees_report.csv',
        'columns': [
            ('receipt_no', 'Receipt'), ('student_id', 'Student ID'),
            ('name', 'Name'), ('semester', 'Semester'), ('amount', 'Amount'),
            ('method', 'Method'), ('payment_date', 'Date'),
        ],
        'sql': (
            'SELECT p.receipt_no AS receipt_no, s.student_id AS student_id, '
            'CONCAT(s.first_name, " ", s.last_name) AS name, '
            'f.semester AS semester, p.amount AS amount, p.method AS method, '
            'p.payment_date AS payment_date '
            'FROM payments p '
            'JOIN students s ON s.id = p.student_id '
            'LEFT JOIN fees f ON f.id = p.fee_id '
            'ORDER BY p.payment_date, p.receipt_no'
        ),
    },
    'attendance': {
        'filename': 'attendance_report.csv',
        'columns': [
            ('student_id', 'Student ID'), ('name', 'Name'), ('course_name', 'Course'),
            ('semester', 'Semester'), ('classes', 'Classes'), ('present', 'Present'),
            ('absent', 'Absent'), ('late', 'Late'), ('percentage', 'Percentage'),
        ],
        'params': lambda: _report_period(),
        'sql': (
            'SELECT s.student_id AS student_id, '
            'CONCAT(s.first_name, " ", s.last_name) AS name, '
            'c.name AS course_name, s.semester AS semester, '
            'COUNT(a.id) AS classes, COALESCE(SUM(a.status = "present"), 0) AS present, '
            'COALESCE(SUM(a.status = "absent"), 0) AS absent, '
            'COALESCE(SUM(a.status = "late"), 0) AS late, '
            'ROUND(100 * SUM(a.status = "present") / COUNT(a.id), 1) AS percentage '
            'FROM attendance a JOIN students s ON s.id = a.student_id '
            'LEFT JOIN courses c ON c.id = s.course_id '
            'WHERE YEAR(a.class_date) = %s AND MONTH(a.class_date) = %s '
            'GROUP BY s.id, c.name ORDER BY percentage ASC, s.first_name'
        ),
    },
    'faculty_attendance': {
        'filename': 'faculty_attendance_report.csv',
        'columns': [
            ('faculty_id', 'Faculty ID'), ('name', 'Name'), ('department_name', 'Department'),
            ('classes', 'Classes'), ('present', 'Present'), ('absent', 'Absent'),
            ('leave_count', 'Leave'), ('late', 'Late'), ('percentage', 'Percentage'),
        ],
        'params': lambda: _report_period(),
        'sql': (
            'SELECT f.faculty_id AS faculty_id, '
            'CONCAT(f.first_name, " ", f.last_name) AS name, '
            'd.name AS department_name, COUNT(fa.id) AS classes, '
            'COALESCE(SUM(fa.status = "present"), 0) AS present, '
            'COALESCE(SUM(fa.status = "absent"), 0) AS absent, '
            'COALESCE(SUM(fa.status = "leave"), 0) AS leave_count, '
            'COALESCE(SUM(fa.status = "late"), 0) AS late, '
            'ROUND(100 * SUM(fa.status = "present") / COUNT(fa.id), 1) AS percentage '
            'FROM faculty f '
            'LEFT JOIN faculty_attendance fa ON fa.faculty_id = f.id '
            'AND YEAR(fa.attendance_date) = %s AND MONTH(fa.attendance_date) = %s '
            'LEFT JOIN departments d ON d.id = f.department_id '
            'GROUP BY f.id, d.name ORDER BY percentage DESC, f.first_name'
        ),
    },
    'exam_results': {
        'filename': 'exam_results_report.csv',
        'columns': [
            ('student_id', 'Student ID'), ('name', 'Name'), ('exam_name', 'Examination'),
            ('exam_type', 'Exam Type'), ('subject_code', 'Subject Code'),
            ('subject_name', 'Subject'), ('internal_marks', 'Internal'),
            ('external_marks', 'External'), ('total_marks', 'Total'),
            ('max_marks', 'Maximum'), ('percentage', 'Percentage'),
            ('grade', 'Grade'), ('status', 'Status'), ('published_at', 'Published'),
        ],
        'sql': (
            'SELECT s.student_id AS student_id, '
            'CONCAT(s.first_name, " ", s.last_name) AS name, '
            'e.name AS exam_name, e.exam_type AS exam_type, '
            'sub.code AS subject_code, sub.name AS subject_name, '
            'r.internal_marks AS internal_marks, r.external_marks AS external_marks, '
            'r.total_marks AS total_marks, r.max_marks AS max_marks, '
            'r.percentage AS percentage, r.grade AS grade, r.status AS status, '
            'r.published_at AS published_at '
            'FROM results r JOIN students s ON s.id = r.student_id '
            'JOIN examinations e ON e.id = r.examination_id '
            'JOIN subjects sub ON sub.id = r.subject_id '
            'ORDER BY e.start_date DESC, s.student_id, sub.name'
        ),
    },
    'library': {
        'filename': 'library_report.csv',
        'columns': [
            ('title', 'Title'), ('author', 'Author'), ('category', 'Category'),
            ('quantity', 'Copies'), ('available', 'Available'), ('issued', 'Issued'),
            ('shelf_location', 'Shelf'),
        ],
        'sql': (
            'SELECT title, author, category, quantity, available, '
            '(quantity - available) AS issued, shelf_location '
            'FROM library_books ORDER BY title'
        ),
    },
}


def _csv_value(value):
    """Convert a MySQL value into a stable, Excel-readable CSV value."""
    if value is None:
        return ''
    if isinstance(value, (datetime, date, time)):
        return value.isoformat(sep=' ') if isinstance(value, datetime) else str(value)
    if isinstance(value, Decimal):
        return format(value, 'f')
    if isinstance(value, bytes):
        return value.decode('utf-8', errors='replace')
    return str(value)


@reports_bp.route('/')
@staff_required
def index():
    cards = [
        ('Student Report', 'students', 'Enrolment, department and semester breakdown'),
        ('Faculty Report', 'faculty', 'Staff strength, qualifications and workload'),
        ('Attendance Report', 'attendance', 'Monthly student attendance and low-attendance alerts'),
        ('Faculty Attendance', 'faculty_attendance', 'Monthly staff presence, leave and late arrivals'),
        ('Fee Collection Report', 'fees', 'Billing, collection and payment-method analysis'),
        ('Examination Report', 'exams', 'Performance, pass rate and grade distribution'),
        ('Library Report', 'library', 'Catalogue copies, availability and active loans'),
        ('Subject Allocation', 'subjects', 'Subject-to-faculty mapping and timetable load'),
    ]
    return render_template('modules/reports/index.html', cards=cards)


@reports_bp.route('/students')
@staff_required
def students():
    clause, params = ['1=1'], []
    for field in ('department_id', 'course_id', 'semester', 'status'):
        v = request.args.get(field)
        if v:
            clause.append(f's.{field} = %s')
            params.append(v)
    where = ' AND '.join(clause)
    rows = query('SELECT s.student_id, CONCAT(s.first_name," ",s.last_name) AS name, '
                 'd.name AS department_name, c.name AS course_name, s.semester, s.admission_date, s.status, '
                 '(SELECT COUNT(*) FROM attendance a WHERE a.student_id=s.id) AS classes, '
                 '(SELECT ROUND(100*SUM(a.status="present")/COUNT(a.id),1) FROM attendance a '
                 'WHERE a.student_id=s.id) AS attendance_pct, '
                 '(SELECT COALESCE(SUM(f.amount-f.paid_amount),0) FROM fees f WHERE f.student_id=s.id) AS dues '
                 'FROM students s LEFT JOIN departments d ON d.id=s.department_id '
                 'LEFT JOIN courses c ON c.id=s.course_id WHERE ' + where + ' ORDER BY s.first_name', params)
    breakdown = query('SELECT d.name, COUNT(s.id) AS total FROM departments d '
                      'LEFT JOIN students s ON s.department_id=d.id GROUP BY d.id ORDER BY total DESC')
    return render_template('modules/reports/students.html', rows=rows, breakdown=breakdown,
                           departments=query('SELECT id, name FROM departments ORDER BY name'),
                           courses=query('SELECT id, name FROM courses ORDER BY name'))


@reports_bp.route('/faculty')
@staff_required
def faculty():
    dept = request.args.get('department_id')
    clause = 'WHERE f.department_id = %s' if dept else ''
    params = (dept,) if dept else ()
    rows = query('SELECT f.faculty_id, CONCAT(f.first_name," ",f.last_name) AS name, f.designation, '
                 'f.qualification, d.name AS department_name, f.join_date, '
                 '(SELECT COUNT(*) FROM faculty_subjects fs WHERE fs.faculty_id=f.id) AS subjects, '
                 '(SELECT COUNT(*) FROM timetables t WHERE t.faculty_id=f.id) AS sessions, '
                 '(SELECT COUNT(*) FROM faculty_attendance fa WHERE fa.faculty_id=f.id '
                 'AND fa.status="present") AS present_days '
                 'FROM faculty f LEFT JOIN departments d ON d.id=f.department_id ' + clause +
                 ' ORDER BY d.name, f.first_name', params)
    return render_template('modules/reports/faculty.html', rows=rows,
                           departments=query('SELECT id, name FROM departments ORDER BY name'))


@reports_bp.route('/attendance')
@staff_required
def attendance():
    year, month = _report_period()
    rows = query('SELECT s.student_id, CONCAT(s.first_name," ",s.last_name) AS name, '
                 'c.name AS course_name, s.semester, '
                 'COUNT(a.id) AS classes, SUM(a.status="present") AS present, '
                 'SUM(a.status="absent") AS absent, SUM(a.status="late") AS late, '
                 'ROUND(100*SUM(a.status="present")/COUNT(a.id),1) AS percentage '
                 'FROM attendance a JOIN students s ON s.id=a.student_id '
                 'LEFT JOIN courses c ON c.id=s.course_id '
                 'WHERE YEAR(a.class_date)=%s AND MONTH(a.class_date)=%s '
                 'GROUP BY s.id, c.name ORDER BY percentage ASC, s.first_name', (year, month))
    trend = query('SELECT DATE_FORMAT(class_date, "%d %b") AS day, '
                  'ROUND(100*SUM(status="present")/COUNT(*),1) AS percentage '
                  'FROM attendance WHERE YEAR(class_date)=%s AND MONTH(class_date)=%s '
                  'GROUP BY class_date ORDER BY class_date', (year, month))
    totals = query(
        'SELECT COUNT(*) AS classes, COALESCE(SUM(status="present"),0) AS present, '
        'COALESCE(SUM(status="absent"),0) AS absent, COALESCE(SUM(status="late"),0) AS late '
        'FROM attendance WHERE YEAR(class_date)=%s AND MONTH(class_date)=%s',
        (year, month), one=True)
    totals['percentage'] = round(
        100.0 * int(totals['present'] or 0) / int(totals['classes'] or 1), 1)
    return render_template('modules/reports/attendance.html', rows=rows, trend=trend,
                           totals=totals, **_period_context(year, month))


@reports_bp.route('/faculty-attendance')
@staff_required
def faculty_attendance():
    year, month = _report_period()
    rows = query(
        'SELECT f.faculty_id, CONCAT(f.first_name," ",f.last_name) AS name, '
        'd.name AS department_name, COUNT(fa.id) AS classes, '
        'COALESCE(SUM(fa.status="present"),0) AS present, '
        'COALESCE(SUM(fa.status="absent"),0) AS absent, '
        'COALESCE(SUM(fa.status="leave"),0) AS leave_count, '
        'COALESCE(SUM(fa.status="late"),0) AS late, '
        'ROUND(100*SUM(fa.status="present")/COUNT(fa.id),1) AS percentage '
        'FROM faculty f '
        'LEFT JOIN faculty_attendance fa ON fa.faculty_id=f.id '
        'AND YEAR(fa.attendance_date)=%s AND MONTH(fa.attendance_date)=%s '
        'LEFT JOIN departments d ON d.id=f.department_id '
        'GROUP BY f.id, d.name ORDER BY percentage DESC, f.first_name', (year, month))
    totals = query(
        'SELECT COUNT(*) AS classes, COALESCE(SUM(status="present"),0) AS present, '
        'COALESCE(SUM(status="absent"),0) AS absent, '
        'COALESCE(SUM(status="leave"),0) AS leave_count, '
        'COALESCE(SUM(status="late"),0) AS late '
        'FROM faculty_attendance WHERE YEAR(attendance_date)=%s AND MONTH(attendance_date)=%s',
        (year, month), one=True)
    totals['percentage'] = round(
        100.0 * int(totals['present'] or 0) / int(totals['classes'] or 1), 1)
    return render_template('modules/reports/faculty_attendance.html', rows=rows,
                           totals=totals, **_period_context(year, month))


@reports_bp.route('/subjects')
@staff_required
def subjects():
    rows = query(
        'SELECT s.code AS subject_code, s.name AS subject_name, s.semester, '
        's.credits, s.subject_type, c.name AS course_name, c.code AS course_code, '
        'COALESCE(CONCAT(f.first_name," ",f.last_name), "Unassigned") AS faculty_name, '
        'f.faculty_id, fs.academic_year, '
        '(SELECT COUNT(*) FROM timetables t WHERE t.subject_id=s.id) AS sessions '
        'FROM subjects s JOIN courses c ON c.id=s.course_id '
        'LEFT JOIN faculty_subjects fs ON fs.subject_id=s.id '
        'LEFT JOIN faculty f ON f.id=fs.faculty_id '
        'ORDER BY c.name, s.semester, s.name')
    return render_template('modules/reports/subjects.html', rows=rows)


@reports_bp.route('/library')
@staff_required
def library():
    books = query(
        'SELECT id, title, author, category, quantity, available, '
        '(quantity - available) AS issued, shelf_location '
        'FROM library_books ORDER BY title')
    totals = query(
        'SELECT COUNT(*) AS titles, COALESCE(SUM(quantity),0) AS copies, '
        'COALESCE(SUM(available),0) AS available, '
        'COALESCE(SUM(quantity-available),0) AS issued, '
        'COALESCE(SUM(available=0),0) AS unavailable_titles FROM library_books', one=True)
    loans = query(
        'SELECT i.id, b.title, s.student_id, CONCAT(s.first_name," ",s.last_name) AS name, '
        'i.issue_date, i.due_date, i.status FROM book_issues i '
        'JOIN library_books b ON b.id=i.book_id JOIN students s ON s.id=i.student_id '
        'ORDER BY i.status="issued" DESC, i.due_date ASC, i.id DESC LIMIT 15')
    overdue = query(
        'SELECT COUNT(*) AS n FROM book_issues WHERE status="issued" AND due_date < %s',
        (college_today(),), one=True)['n']
    return render_template('modules/reports/library.html', books=books, totals=totals,
                           loans=loans, overdue=overdue)


@reports_bp.route('/fees')
@staff_required
def fees():
    monthly = query('SELECT DATE_FORMAT(payment_date, "%b %Y") AS label, SUM(amount) AS total, '
                    'COUNT(*) AS count FROM payments GROUP BY YEAR(payment_date), MONTH(payment_date) '
                    'ORDER BY YEAR(payment_date), MONTH(payment_date)')
    methods = query('SELECT method, SUM(amount) AS total, COUNT(*) AS count FROM payments GROUP BY method')
    dues = query('SELECT s.student_id, CONCAT(s.first_name," ",s.last_name) AS name, '
                 'c.name AS course_name, SUM(f.amount) AS billed, SUM(f.paid_amount) AS paid, '
                 'SUM(f.amount-f.paid_amount) AS balance FROM fees f JOIN students s ON s.id=f.student_id '
                 'LEFT JOIN courses c ON c.id=s.course_id GROUP BY s.id HAVING balance > 0 '
                 'ORDER BY balance DESC')
    totals = query('SELECT COALESCE(SUM(amount),0) AS billed, COALESCE(SUM(paid_amount),0) AS collected, '
                   'COALESCE(SUM(amount-paid_amount),0) AS balance FROM fees', one=True)
    return render_template('modules/reports/fees.html', monthly=monthly, methods=methods,
                           dues=dues, totals=totals)


@reports_bp.route('/exams')
@staff_required
def exams():
    rows = query('SELECT e.name, e.exam_type, e.academic_year, c.name AS course_name, '
                 'COUNT(r.id) AS entries, ROUND(AVG(r.percentage),2) AS average, '
                 'SUM(r.status="pass") AS passed, SUM(r.status="fail") AS failed, '
                 'ROUND(100*SUM(r.status="pass")/COUNT(r.id),1) AS pass_rate '
                 'FROM examinations e JOIN courses c ON c.id=e.course_id '
                 'LEFT JOIN results r ON r.examination_id=e.id GROUP BY e.id ORDER BY e.start_date DESC')
    grades = query('SELECT grade, COUNT(*) AS total FROM results GROUP BY grade ORDER BY grade')
    totals = query(
        'SELECT COUNT(*) AS entries, COALESCE(SUM(status="pass"),0) AS passed, '
        'COALESCE(SUM(status="fail"),0) AS failed, ROUND(AVG(percentage),2) AS average '
        'FROM results', one=True)
    totals['pass_rate'] = round(
        100.0 * int(totals['passed'] or 0) / int(totals['entries'] or 1), 1)
    return render_template('modules/reports/exams.html', rows=rows, grades=grades,
                           totals=totals)


@reports_bp.route('/export/<string:kind>.csv')
@staff_required
def export(kind):
    if kind not in EXPORT_FORMATS:
        flash('Unknown export type.', 'error')
        return redirect(url_for('reports.index'))
    config = EXPORT_FORMATS[kind]
    columns = config['columns']
    params = config.get('params', lambda: ())()
    out = io.StringIO(newline='')
    writer = csv.writer(out, lineterminator='\r\n', quoting=csv.QUOTE_MINIMAL)
    writer.writerow([label for _, label in columns])
    for row in query(config['sql'], params):
        writer.writerow([_csv_value(row.get(key)) for key, _ in columns])
    # The BOM makes Excel detect UTF-8 automatically (important for Indian
    # names and other non-ASCII text in student/faculty records).
    payload = '\ufeff' + out.getvalue()
    return Response(
        payload,
        content_type='text/csv; charset=utf-8',
        headers={'Content-Disposition': f'attachment; filename="{config["filename"]}"'},
    )
