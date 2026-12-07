"""Examinations, schedules, marks entry, results and mark sheets."""
from datetime import date, datetime

from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, send_file, url_for)
from werkzeug.security import check_password_hash

from ..db import Pagination, execute, query, transaction
from ..decorators import admin_required, login_required, staff_required
from ..utils import calculate_result, current_academic_year, log_activity, validate_form

examinations_bp = Blueprint('examinations', __name__, url_prefix='/examinations')


@examinations_bp.route('/')
@login_required
def index():
    if g.current_user['role'] == 'student':
        return redirect(url_for('examinations.my_results'))
    clause, params = ['1=1'], []
    for field in ('course_id', 'semester', 'exam_type', 'status'):
        value = request.args.get(field, '').strip()
        if value:
            clause.append(f'e.{field} = %s')
            params.append(value)
    sql = ('SELECT e.*, c.name AS course_name, '
           '(SELECT COUNT(*) FROM exam_subjects es WHERE es.exam_id = e.id) AS subject_count, '
           '(SELECT COUNT(*) FROM results r WHERE r.examination_id = e.id) AS result_count '
           'FROM examinations e JOIN courses c ON c.id = e.course_id WHERE ' + ' AND '.join(clause) +
           ' ORDER BY e.start_date DESC')
    count = 'SELECT COUNT(*) AS total FROM examinations e WHERE ' + ' AND '.join(clause)
    page = Pagination(sql, count, params, request.args.get('page', 1))
    stats = query('SELECT COUNT(*) AS total, SUM(status = "scheduled") AS scheduled, '
                  'SUM(status = "published") AS published FROM examinations', one=True)
    return render_template('modules/examinations/index.html', page=page, stats=stats,
                           courses=query('SELECT id, name FROM courses ORDER BY name'))


@examinations_bp.route('/create', methods=['GET', 'POST'])
@admin_required
def create():
    values = {}
    if request.method == 'POST':
        values = {k: (request.form.get(k) or '').strip() for k in
                  ('name', 'exam_type', 'course_id', 'semester', 'academic_year',
                   'start_date', 'end_date', 'description', 'status')}
        errors = validate_form(request.form, {
            'name': {'required': True, 'label': 'Examination name'},
            'course_id': {'required': True, 'label': 'Course'},
            'semester': {'required': True, 'min': 1, 'max': 12, 'label': 'Semester'},
            'start_date': {'required': True, 'date': True, 'label': 'Start date'},
            'end_date': {'required': True, 'date': True, 'label': 'End date'},
        })
        for e in errors:
            flash(e, 'error')
        if not errors:
            exam_id, _ = execute(
                'INSERT INTO examinations (name, exam_type, course_id, semester, academic_year, '
                'start_date, end_date, description, status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                (values['name'], values['exam_type'], values['course_id'], values['semester'],
                 values['academic_year'] or current_academic_year(), values['start_date'],
                 values['end_date'], values['description'] or None, values['status']))
            log_activity('Created examination', 'Examinations', values['name'])
            flash('Examination created. Now add its subject schedule.', 'success')
            return redirect(url_for('examinations.schedule_edit', exam_id=exam_id))
    return render_template('modules/examinations/form.html', values=values, record=None,
                           courses=query('SELECT id, name FROM courses ORDER BY name'))


@examinations_bp.route('/<int:exam_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit(exam_id):
    record = query('SELECT * FROM examinations WHERE id = %s', (exam_id,), one=True)
    if not record:
        abort(404)
    values = dict(record)
    if request.method == 'POST':
        values.update({k: (request.form.get(k) or '').strip() for k in
                       ('name', 'exam_type', 'course_id', 'semester', 'academic_year',
                        'start_date', 'end_date', 'description', 'status')})
        execute('UPDATE examinations SET name=%s, exam_type=%s, course_id=%s, semester=%s, '
                'academic_year=%s, start_date=%s, end_date=%s, description=%s, status=%s WHERE id=%s',
                (values['name'], values['exam_type'], values['course_id'], values['semester'],
                 values['academic_year'], values['start_date'], values['end_date'],
                 values['description'] or None, values['status'], exam_id))
        log_activity('Updated examination', 'Examinations', values['name'])
        flash('Examination updated.', 'success')
        return redirect(url_for('examinations.index'))
    return render_template('modules/examinations/form.html', values=values, record=record,
                           courses=query('SELECT id, name FROM courses ORDER BY name'))


@examinations_bp.route('/<int:exam_id>/delete', methods=['POST'])
@admin_required
def delete(exam_id):
    exam = query('SELECT name FROM examinations WHERE id = %s', (exam_id,), one=True)
    if not exam:
        abort(404)
    execute('DELETE FROM examinations WHERE id = %s', (exam_id,))
    log_activity('Deleted examination', 'Examinations', exam['name'])
    flash('Examination deleted.', 'success')
    return redirect(url_for('examinations.index'))


@examinations_bp.route('/<int:exam_id>/schedule')
@login_required
def schedule(exam_id):
    exam = query('SELECT e.*, c.name AS course_name FROM examinations e '
                 'JOIN courses c ON c.id = e.course_id WHERE e.id = %s', (exam_id,), one=True)
    if not exam:
        abort(404)
    rows = query('SELECT es.*, s.name AS subject_name, s.code FROM exam_subjects es '
                 'JOIN subjects s ON s.id = es.subject_id WHERE es.exam_id = %s '
                 'ORDER BY es.exam_date, es.start_time', (exam_id,))
    return render_template('modules/examinations/schedule.html', exam=exam, rows=rows)


@examinations_bp.route('/<int:exam_id>/schedule/edit', methods=['GET', 'POST'])
@admin_required
def schedule_edit(exam_id):
    exam = query('SELECT e.*, c.name AS course_name FROM examinations e JOIN courses c ON c.id = e.course_id '
                 'WHERE e.id = %s', (exam_id,), one=True)
    if not exam:
        abort(404)
    if request.method == 'POST':
        subject_id = request.form.get('subject_id')
        exam_date = request.form.get('exam_date')
        start = request.form.get('start_time') or '09:00'
        end = request.form.get('end_time') or '12:00'
        max_marks = request.form.get('max_marks') or 100
        try:
            execute('INSERT INTO exam_subjects (exam_id, subject_id, exam_date, start_time, end_time, max_marks) '
                    'VALUES (%s,%s,%s,%s,%s,%s)', (exam_id, subject_id, exam_date, start, end, max_marks))
            flash('Subject added to the examination schedule.', 'success')
        except Exception as exc:
            flash(f'Could not add subject: {exc}', 'error')
        return redirect(url_for('examinations.schedule_edit', exam_id=exam_id))
    rows = query('SELECT es.*, s.name AS subject_name, s.code FROM exam_subjects es '
                 'JOIN subjects s ON s.id = es.subject_id WHERE es.exam_id = %s ORDER BY es.exam_date', (exam_id,))
    subjects = query('SELECT id, name, code FROM subjects WHERE course_id = %s AND semester = %s ORDER BY name',
                     (exam['course_id'], exam['semester']))
    return render_template('modules/examinations/schedule_edit.html', exam=exam, rows=rows, subjects=subjects)


@examinations_bp.route('/<int:exam_id>/schedule/<int:row_id>/remove', methods=['POST'])
@admin_required
def schedule_remove(exam_id, row_id):
    execute('DELETE FROM exam_subjects WHERE id = %s AND exam_id = %s', (row_id, exam_id))
    flash('Subject removed from schedule.', 'success')
    return redirect(url_for('examinations.schedule_edit', exam_id=exam_id))


@examinations_bp.route('/marks', methods=['GET', 'POST'])
@staff_required
def enter_marks():
    exam_id = request.args.get('exam_id') or request.form.get('exam_id')
    subject_id = request.args.get('subject_id') or request.form.get('subject_id')
    exams = query('SELECT e.id, e.name, c.name AS course_name, e.semester FROM examinations e '
                  'JOIN courses c ON c.id = e.course_id ORDER BY e.start_date DESC')
    subjects = []
    students = []
    max_marks = 100
    exam = None
    if exam_id:
        exam = query('SELECT * FROM examinations WHERE id = %s', (exam_id,), one=True)
        if exam:
            subjects = query('SELECT es.id, es.max_marks, s.id AS subject_id, s.name FROM exam_subjects es '
                             'JOIN subjects s ON s.id = es.subject_id WHERE es.exam_id = %s ORDER BY s.name', (exam_id,))
            if g.current_user['role'] == 'faculty':
                allowed = {r['subject_id'] for r in query(
                    'SELECT subject_id FROM faculty_subjects WHERE faculty_id = %s',
                    (g.current_user.get('faculty_id'),))}
                subjects = [s for s in subjects if s['subject_id'] in allowed]
    if exam_id and subject_id:
        cfg = query('SELECT es.max_marks, es.exam_date FROM exam_subjects es WHERE es.exam_id = %s AND es.subject_id = %s',
                    (exam_id, subject_id), one=True)
        if not cfg:
            flash('This subject is not part of the examination schedule.', 'error')
        else:
            max_marks = cfg['max_marks']
            students = query('SELECT s.id, s.student_id, CONCAT(s.first_name, " ", s.last_name) AS name '
                             'FROM students s WHERE s.course_id = %s AND s.semester = %s AND s.status = "active" '
                             'ORDER BY s.first_name', (exam['course_id'], exam['semester']))
            if request.method == 'POST':
                records = []
                for student in students:
                    raw_internal = request.form.get(f'internal_{student["id"]}')
                    raw_external = request.form.get(f'external_{student["id"]}')
                    if raw_internal is None and raw_external is None:
                        continue
                    try:
                        internal = float(raw_internal or 0)
                        external = float(raw_external or 0)
                    except ValueError:
                        continue
                    if internal > float(max_marks) / 2 or external > float(max_marks):
                        continue
                    result = calculate_result(internal, external, max_marks)
                    records.append((student['id'], subject_id, exam_id, internal, external,
                                    result['total_marks'], max_marks, result['percentage'],
                                    result['grade'], result['status'],
                                    datetime.now() if exam['status'] == 'published' else None))
                if records:
                    with transaction():
                        executemany_marks(records)
                    log_activity('Entered marks', 'Examinations', f'Exam #{exam_id}, subject #{subject_id}')
                    flash(f'Marks saved for {len(records)} students.', 'success')
                else:
                    flash('No valid marks were submitted.', 'error')
    existing = {}
    if exam_id and subject_id:
        for r in query('SELECT * FROM results WHERE examination_id = %s AND subject_id = %s', (exam_id, subject_id)):
            existing[r['student_id']] = r
    return render_template('modules/examinations/marks.html', exams=exams, subjects=subjects,
                           students=students, exam_id=exam_id, subject_id=subject_id,
                           existing=existing, max_marks=max_marks)


def executemany_marks(records):
    from ..db import executemany
    executemany(
        'INSERT INTO results (student_id, subject_id, examination_id, internal_marks, external_marks, '
        'total_marks, max_marks, percentage, grade, status, published_at) '
        'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) '
        'ON DUPLICATE KEY UPDATE internal_marks = VALUES(internal_marks), external_marks = VALUES(external_marks), '
        'total_marks = VALUES(total_marks), percentage = VALUES(percentage), grade = VALUES(grade), '
        'status = VALUES(status), published_at = VALUES(published_at)', records)


@examinations_bp.route('/results')
@login_required
def results():
    if g.current_user['role'] == 'student':
        return redirect(url_for('examinations.my_results'))
    clause, params = ['1=1'], []
    if request.args.get('exam_id'):
        clause.append('r.examination_id = %s')
        params.append(request.args['exam_id'])
    if request.args.get('q'):
        clause.append('(s.first_name LIKE %s OR s.last_name LIKE %s OR s.student_id LIKE %s)')
        term = f"%{request.args['q']}%"
        params.extend([term, term, term])
    sql = ('SELECT r.*, s.student_id AS student_code, CONCAT(s.first_name, " ", s.last_name) AS student_name, '
           'sb.name AS subject_name, e.name AS exam_name FROM results r '
           'JOIN students s ON s.id = r.student_id JOIN subjects sb ON sb.id = r.subject_id '
           'JOIN examinations e ON e.id = r.examination_id WHERE ' + ' AND '.join(clause) +
           ' ORDER BY r.created_at DESC')
    page = Pagination(sql, 'SELECT COUNT(*) AS total FROM results r JOIN students s ON s.id = r.student_id '
                      'WHERE ' + ' AND '.join(clause), params, request.args.get('page', 1))
    return render_template('modules/examinations/results.html', page=page,
                           exams=query('SELECT id, name FROM examinations ORDER BY start_date DESC'))


@examinations_bp.route('/results/student/<int:student_id>')
@staff_required
def student_result(student_id):
    return _result_page(student_id, own=False)


@examinations_bp.route('/my-results')
@login_required
def my_results():
    if g.current_user['role'] != 'student':
        return redirect(url_for('examinations.results'))
    return _result_page(int(g.current_user.get('student_id') or 0), own=True)


def _result_page(student_id, own):
    student = query('SELECT s.*, CONCAT(s.first_name, " ", s.last_name) AS name, '
                    'c.name AS course_name, d.name AS department_name FROM students s '
                    'LEFT JOIN courses c ON c.id = s.course_id LEFT JOIN departments d ON d.id = s.department_id '
                    'WHERE s.id = %s', (student_id,), one=True)
    if not student:
        abort(404)
    exams = query('SELECT r.examination_id, e.name AS exam_name, e.exam_type, e.academic_year, '
                  'e.status AS exam_status, ROUND(AVG(r.percentage), 2) AS avg_pct, '
                  'SUM(r.status = "pass") AS passed, COUNT(*) AS subjects, '
                  'MAX(r.published_at) AS published_at '
                  'FROM results r JOIN examinations e ON e.id = r.examination_id '
                  'WHERE r.student_id = %s GROUP BY r.examination_id, e.name, e.exam_type, '
                  'e.academic_year, e.status ORDER BY e.start_date DESC', (student_id,))
    return render_template('modules/examinations/result.html', student=student, exams=exams, own=own)


@examinations_bp.route('/results/student/<int:student_id>/detail/<int:exam_id>')
@login_required
def result_detail(student_id, exam_id):
    sid = int(g.current_user.get('student_id') or 0)
    if g.current_user['role'] == 'student' and sid != student_id:
        abort(403)
    student = query('SELECT s.*, CONCAT(s.first_name, " ", s.last_name) AS name, '
                    'c.name AS course_name, d.name AS department_name FROM students s '
                    'LEFT JOIN courses c ON c.id = s.course_id LEFT JOIN departments d ON d.id = s.department_id '
                    'WHERE s.id = %s', (student_id,), one=True)
    exam = query('SELECT * FROM examinations WHERE id = %s', (exam_id,), one=True)
    if not student or not exam:
        abort(404)
    rows = query('SELECT r.*, sb.name AS subject_name, sb.code FROM results r '
                 'JOIN subjects sb ON sb.id = r.subject_id WHERE r.student_id = %s AND r.examination_id = %s '
                 'ORDER BY sb.name', (student_id, exam_id))
    avg = round(sum(float(r['percentage']) for r in rows) / len(rows), 2) if rows else 0
    return render_template('modules/examinations/result_detail.html', student=student, exam=exam,
                           rows=rows, avg=avg)


@examinations_bp.route('/results/student/<int:student_id>/marksheet/<int:exam_id>.pdf')
@login_required
def marksheet_pdf(student_id, exam_id):
    sid = int(g.current_user.get('student_id') or 0)
    if g.current_user['role'] == 'student' and sid != student_id:
        abort(403)
    from ..services.pdf import marksheet
    return send_file(marksheet(student_id, exam_id), as_attachment=True,
                     download_name=f'marksheet_{student_id}_{exam_id}.pdf', mimetype='application/pdf')
