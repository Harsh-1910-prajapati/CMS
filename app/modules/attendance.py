"""Student and faculty attendance marking, reports and alerts."""
from datetime import datetime

from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)

from ..db import executemany, execute, query
from ..decorators import admin_required, login_required, staff_required
from ..utils import (attendance_percentage, college_today, current_academic_year,
                     log_activity)

attendance_bp = Blueprint('attendance', __name__, url_prefix='/attendance')


def my_student_id():
    user = g.current_user or {}
    return int(user.get('student_id') or 0) if user.get('role') == 'student' else None


@attendance_bp.route('/')
@login_required
def index():
    if g.current_user['role'] == 'student':
        return redirect(url_for('attendance.my_attendance'))
    summary = query(
        'SELECT (SELECT COUNT(*) FROM attendance WHERE class_date = CURDATE()) AS today_marked, '
        '(SELECT COUNT(*) FROM students WHERE status = "active") AS total_students, '
        '(SELECT COUNT(*) FROM attendance WHERE status = "absent" AND class_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)) AS absences_30d, '
        '(SELECT COUNT(*) FROM faculty_attendance WHERE attendance_date = CURDATE()) AS faculty_today', one=True)
    alerts = query(
        'SELECT s.id, s.student_id, CONCAT(s.first_name, " ", s.last_name) AS name, '
        'COUNT(a.id) AS classes, SUM(a.status = "present") AS present, '
        'ROUND(100 * SUM(a.status = "present") / COUNT(a.id), 1) AS percentage '
        'FROM attendance a JOIN students s ON s.id = a.student_id '
        'WHERE a.class_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY) '
        'GROUP BY s.id HAVING percentage < 75 ORDER BY percentage ASC LIMIT 8')
    return render_template('modules/attendance/index.html', summary=summary, alerts=alerts)


def accessible_subjects():
    if g.current_user['role'] == 'faculty':
        fid = g.current_user.get('faculty_id')
        return query('SELECT s.id, s.name, s.code, c.name AS course_name FROM faculty_subjects fs '
                     'JOIN subjects s ON s.id = fs.subject_id JOIN courses c ON c.id = s.course_id '
                     'WHERE fs.faculty_id = %s ORDER BY s.name', (fid,))
    return query('SELECT s.id, s.name, s.code, c.name AS course_name FROM subjects s '
                 'JOIN courses c ON c.id = s.course_id ORDER BY c.name, s.semester, s.name')


@attendance_bp.route('/mark', methods=['GET', 'POST'])
@staff_required
def mark():
    subjects = accessible_subjects()
    selected_subject = request.args.get('subject_id') or request.form.get('subject_id')
    class_date = request.args.get('class_date') or request.form.get('class_date') or college_today().isoformat()
    students = []
    error = None
    if selected_subject:
        subject = query('SELECT s.*, c.name AS course_name FROM subjects s JOIN courses c ON c.id = s.course_id '
                        'WHERE s.id = %s', (selected_subject,), one=True)
        if not subject:
            abort(404)
        if g.current_user['role'] == 'faculty' and not any(str(s['id']) == str(selected_subject) for s in subjects):
            abort(403)
        students = query('SELECT s.id, s.student_id, CONCAT(s.first_name, " ", s.last_name) AS name '
                         'FROM students s WHERE s.course_id = %s AND s.semester = %s AND s.status = "active" '
                         'ORDER BY s.first_name', (subject['course_id'], subject['semester']))
        if request.method == 'POST':
            try:
                parsed = datetime.strptime(class_date, '%Y-%m-%d').date()
                if parsed > college_today():
                    error = 'Attendance date cannot be in the future.'
            except ValueError:
                error = 'Enter a valid attendance date.'
            if not error:
                records = []
                for student in students:
                    status = request.form.get(f'status_{student["id"]}')
                    if status in ('present', 'absent', 'late'):
                        records.append((student['id'], selected_subject,
                                        g.current_user.get('faculty_id') or None, class_date, status,
                                        g.current_user['id']))
                if not records:
                    error = 'Mark at least one student as present or absent.'
                else:
                    executemany(
                        'INSERT INTO attendance (student_id, subject_id, faculty_id, class_date, status, marked_by) '
                        'VALUES (%s,%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE status = VALUES(status), '
                        'marked_by = VALUES(marked_by), marked_at = NOW()', records)
                    log_activity('Marked attendance', 'Attendance', f'{len(records)} records on {class_date}')
                    flash(f'Attendance saved for {len(records)} students.', 'success')
                    return redirect(url_for('attendance.mark', subject_id=selected_subject, class_date=class_date))
    if error:
        flash(error, 'error')
    existing = {}
    if selected_subject and class_date:
        for row in query('SELECT student_id, status FROM attendance WHERE subject_id = %s AND class_date = %s',
                         (selected_subject, class_date)):
            existing[row['student_id']] = row['status']
    return render_template('modules/attendance/mark.html', subjects=subjects, students=students,
                           selected_subject=selected_subject, class_date=class_date, existing=existing)


@attendance_bp.route('/faculty', methods=['GET', 'POST'])
@admin_required
def faculty_attendance():
    if request.method == 'POST':
        mark_date = request.form.get('attendance_date')
        records = []
        for fid, status in request.form.items():
            if fid.startswith('faculty_') and status in ('present', 'absent', 'leave', 'late'):
                records.append((int(fid.replace('faculty_', '')), mark_date, status, g.current_user['id']))
        if records:
            executemany(
                'INSERT INTO faculty_attendance (faculty_id, attendance_date, status, marked_by) '
                'VALUES (%s,%s,%s,%s) ON DUPLICATE KEY UPDATE status = VALUES(status), marked_at = NOW()',
                records)
            log_activity('Marked faculty attendance', 'Attendance', f'{len(records)} records')
            flash('Faculty attendance saved.', 'success')
        else:
            flash('No faculty attendance was marked.', 'error')
    mark_date = request.args.get('attendance_date', college_today().isoformat())
    faculty = query('SELECT f.id, f.faculty_id, CONCAT(f.first_name, " ", f.last_name) AS name, '
                    'd.name AS department_name FROM faculty f LEFT JOIN departments d ON d.id = f.department_id '
                    'WHERE f.status = "active" ORDER BY f.first_name')
    existing = {r['faculty_id']: r['status'] for r in query(
        'SELECT faculty_id, status FROM faculty_attendance WHERE attendance_date = %s', (mark_date,))}
    return render_template('modules/attendance/faculty.html', faculty=faculty,
                           mark_date=mark_date, existing=existing)


@attendance_bp.route('/report')
@login_required
def report():
    month = request.args.get('month', college_today().month, type=int)
    year = request.args.get('year', college_today().year, type=int)
    subject_id = request.args.get('subject_id', '')
    clause, params = ['a.class_date >= %s', 'a.class_date < LAST_DAY(%s) + INTERVAL 1 DAY'], [f'{year}-{month:02d}-01', f'{year}-{month:02d}-01']
    if subject_id:
        clause.append('a.subject_id = %s')
        params.append(subject_id)
    sid = my_student_id()
    if sid:
        clause.append('a.student_id = %s')
        params.append(sid)
    rows = query(
        'SELECT s.id, s.student_id, CONCAT(s.first_name, " ", s.last_name) AS name, d.name AS department_name, '
        'COUNT(a.id) AS classes, SUM(a.status = "present") AS present, '
        'SUM(a.status = "absent") AS absent, SUM(a.status = "late") AS late '
        'FROM attendance a JOIN students s ON s.id = a.student_id '
        'LEFT JOIN departments d ON d.id = s.department_id WHERE ' + ' AND '.join(clause) +
        ' GROUP BY s.id ORDER BY s.first_name', params)
    for row in rows:
        row['percentage'] = attendance_percentage(int(row['present'] or 0), int(row['classes'] or 0))
    subjects = accessible_subjects()
    return render_template('modules/attendance/report.html', rows=rows, subjects=subjects,
                           month=month, year=year, subject_id=subject_id, is_self=bool(sid))


@attendance_bp.route('/my')
@login_required
def my_attendance():
    if g.current_user['role'] != 'student':
        return redirect(url_for('attendance.report'))
    sid = my_student_id()
    return _student_history(sid, own=True)


@attendance_bp.route('/student/<int:student_id>')
@staff_required
def student_history(student_id):
    return _student_history(student_id, own=False)


def _student_history(student_id, own=False):
    student = query('SELECT s.*, CONCAT(s.first_name, " ", s.last_name) AS name, '
                    'c.name AS course_name FROM students s LEFT JOIN courses c ON c.id = s.course_id '
                    'WHERE s.id = %s', (student_id,), one=True)
    if not student:
        abort(404)
    subjects = query(
        'SELECT sb.id, sb.name, sb.code, COUNT(a.id) AS classes, '
        'SUM(a.status = "present") AS present, SUM(a.status = "absent") AS absent, '
        'SUM(a.status = "late") AS late '
        'FROM subjects sb LEFT JOIN attendance a ON a.subject_id = sb.id AND a.student_id = %s '
        'WHERE sb.course_id = %s AND sb.semester = %s GROUP BY sb.id ORDER BY sb.name',
        (student_id, student['course_id'], student['semester']))
    for row in subjects:
        row['percentage'] = attendance_percentage(int(row['present'] or 0), int(row['classes'] or 0))
    history = query('SELECT a.class_date, a.status, sb.name AS subject_name, sb.code, f.first_name AS faculty_first '
                    'FROM attendance a JOIN subjects sb ON sb.id = a.subject_id '
                    'LEFT JOIN faculty f ON f.id = a.faculty_id WHERE a.student_id = %s '
                    'ORDER BY a.class_date DESC LIMIT 40', (student_id,))
    total = query('SELECT COUNT(*) AS classes, SUM(status = "present") AS present FROM attendance WHERE student_id = %s',
                  (student_id,), one=True)
    overall = attendance_percentage(int(total['present'] or 0), int(total['classes'] or 0))
    return render_template('modules/attendance/history.html', student=student, subjects=subjects,
                           history=history, overall=overall, own=own, total=total)
