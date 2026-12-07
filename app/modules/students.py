"""Student management: admissions, profiles, search, documents and history."""
from datetime import date, datetime

from flask import (Blueprint, abort, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import generate_password_hash

from ..db import Pagination, execute, query, transaction
from ..decorators import admin_required, faculty_required, login_required, staff_required
from ..utils import csrf_token, current_academic_year, log_activity, next_code, save_upload, validate_form

students_bp = Blueprint('students', __name__, url_prefix='/students')

BASE_SELECT = (
    'SELECT s.*, d.name AS department_name, c.name AS course_name, '
    'CONCAT(s.first_name, " ", s.last_name) AS full_name '
    'FROM students s LEFT JOIN departments d ON d.id = s.department_id '
    'LEFT JOIN courses c ON c.id = s.course_id '
)


def build_filter():
    where, params = ['1=1'], []
    q = request.args.get('q', '').strip()
    if q:
        where.append('(s.first_name LIKE %s OR s.last_name LIKE %s OR s.student_id LIKE %s OR s.email LIKE %s)')
        params.extend([f'%{q}%'] * 4)
    for field in ('department_id', 'course_id', 'semester', 'status'):
        value = request.args.get(field, '').strip()
        if value:
            where.append(f's.{field} = %s')
            params.append(value)
    return ' AND '.join(where), params


@students_bp.route('/')
@staff_required
def list_view():
    clause, params = build_filter()
    page = Pagination(BASE_SELECT + ' WHERE ' + clause + ' ORDER BY s.created_at DESC, s.id DESC',
                      'SELECT COUNT(*) AS total FROM students s WHERE ' + clause,
                      params, request.args.get('page', 1))
    filters = {
        'departments': query('SELECT id, name FROM departments ORDER BY name'),
        'courses': query('SELECT id, name FROM courses ORDER BY name'),
    }
    return render_template('modules/students/list.html', page=page, filters=filters,
                           active=request.args.to_dict())


def form_rules():
    return {
        'first_name': {'required': True, 'label': 'First name'},
        'last_name': {'required': True, 'label': 'Last name'},
        'email': {'required': True, 'email': True, 'label': 'Email address'},
        'phone': {'phone': True, 'label': 'Phone number'},
        'date_of_birth': {'date': True, 'label': 'Date of birth'},
        'admission_date': {'required': True, 'date': True, 'label': 'Admission date'},
        'department_id': {'required': True, 'digits': True, 'label': 'Department'},
        'course_id': {'required': True, 'digits': True, 'label': 'Course'},
        'semester': {'required': True, 'min': 1, 'max': 12, 'label': 'Semester'},
        'guardian_phone': {'phone': True, 'label': 'Guardian phone'},
    }


def collect(form):
    fields = ['first_name', 'last_name', 'email', 'phone', 'gender', 'date_of_birth',
              'address', 'admission_date', 'admission_type', 'department_id', 'course_id',
              'semester', 'academic_year', 'guardian_name', 'guardian_phone']
    values = {f: (form.get(f) or '').strip() or None for f in fields}
    for key in ('department_id', 'course_id', 'semester'):
        values[key] = values[key] or None
    return values


@students_bp.route('/add', methods=['GET', 'POST'])
@admin_required
def add():
    values = {}
    if request.method == 'POST':
        values = collect(request.form)
        errors = validate_form(request.form, form_rules())
        if query('SELECT id FROM users WHERE email = %s', (values['email'],), one=True):
            errors.append('A user account with this email already exists.')
        if query('SELECT id FROM students WHERE email = %s', (values['email'],), one=True):
            errors.append('A student with this email already exists.')
        photo = request.files.get('photo')
        photo_path = None
        if photo and photo.filename:
            try:
                photo_path = save_upload(photo, 'photos', {'png', 'jpg', 'jpeg', 'gif'}, 'student')
            except ValueError as exc:
                errors.append(str(exc))
        for e in errors:
            flash(e, 'error')
        if not errors:
            student_code = next_code('students', 'student_id', 'STU')
            username = request.form.get('username', '').strip() or student_code.lower()
            if query('SELECT id FROM users WHERE username = %s', (username,), one=True):
                flash('That username is already taken.', 'error')
            else:
                try:
                    with transaction():
                        uid, _ = execute(
                            'INSERT INTO users (username, email, password_hash, role, full_name, phone, must_change_password) '
                            'VALUES (%s, %s, %s, %s, %s, %s, 1)',
                            (username, values['email'], generate_password_hash('College@123'), 'student',
                             f"{values['first_name']} {values['last_name']}", values['phone']))
                        sid, _ = execute(
                            'INSERT INTO students (student_id, user_id, first_name, last_name, email, phone, gender, '
                            'date_of_birth, address, admission_date, admission_type, department_id, course_id, '
                            'semester, academic_year, guardian_name, guardian_phone, photo_path) '
                            'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                            (student_code, uid, values['first_name'], values['last_name'], values['email'],
                             values['phone'], values['gender'] or None, values['date_of_birth'] or None,
                             values['address'], values['admission_date'], values['admission_type'],
                             values['department_id'], values['course_id'], values['semester'],
                             values['academic_year'] or current_academic_year(), values['guardian_name'],
                             values['guardian_phone'], photo_path))
                        execute('INSERT INTO enrollments (student_id, course_id, semester, academic_year) '
                                'VALUES (%s, %s, %s, %s)',
                                (sid, values['course_id'], values['semester'],
                                 values['academic_year'] or current_academic_year()))
                    log_activity('Admitted student', 'Students', student_code)
                    flash(f'Student {student_code} admitted. Default password: College@123', 'success')
                    return redirect(url_for('students.profile', student_id=sid))
                except Exception as exc:
                    flash(f'Could not admit student: {exc}', 'error')
    return render_template('modules/students/form.html', values=values, record=None,
                           departments=query('SELECT id, name FROM departments ORDER BY name'),
                           courses=query('SELECT id, name FROM courses ORDER BY name'),
                           year=current_academic_year())


@students_bp.route('/<int:student_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit(student_id):
    record = query('SELECT * FROM students WHERE id = %s', (student_id,), one=True)
    if not record:
        abort(404)
    values = dict(record)
    if request.method == 'POST':
        values.update(collect(request.form))
        errors = validate_form(request.form, form_rules())
        other = query('SELECT id FROM students WHERE email = %s AND id <> %s', (values['email'], student_id), one=True)
        if other:
            errors.append('Another student uses this email address.')
        photo_path = record['photo_path']
        photo = request.files.get('photo')
        if photo and photo.filename:
            try:
                photo_path = save_upload(photo, 'photos', {'png', 'jpg', 'jpeg', 'gif'}, 'student')
            except ValueError as exc:
                errors.append(str(exc))
        for e in errors:
            flash(e, 'error')
        if not errors:
            try:
                with transaction():
                    execute(
                        'UPDATE students SET first_name=%s,last_name=%s,email=%s,phone=%s,gender=%s,'
                        'date_of_birth=%s,address=%s,admission_date=%s,admission_type=%s,department_id=%s,'
                        'course_id=%s,semester=%s,academic_year=%s,guardian_name=%s,guardian_phone=%s,photo_path=%s '
                        'WHERE id=%s',
                        (values['first_name'], values['last_name'], values['email'], values['phone'],
                         values['gender'] or None, values['date_of_birth'] or None, values['address'],
                         values['admission_date'], values['admission_type'], values['department_id'],
                         values['course_id'], values['semester'], values['academic_year'],
                         values['guardian_name'], values['guardian_phone'], photo_path, student_id))
                    if record['user_id']:
                        execute('UPDATE users SET full_name=%s, email=%s, phone=%s WHERE id=%s',
                                (f"{values['first_name']} {values['last_name']}", values['email'],
                                 values['phone'], record['user_id']))
                log_activity('Updated student', 'Students', record['student_id'])
                flash('Student details updated.', 'success')
                return redirect(url_for('students.profile', student_id=student_id))
            except Exception as exc:
                flash(f'Could not update student: {exc}', 'error')
    return render_template('modules/students/form.html', values=values, record=record,
                           departments=query('SELECT id, name FROM departments ORDER BY name'),
                           courses=query('SELECT id, name FROM courses ORDER BY name'),
                           year=current_academic_year())


@students_bp.route('/<int:student_id>/delete', methods=['POST'])
@admin_required
def delete(student_id):
    student = query(' SELECT * FROM students WHERE id = %s', (student_id,), one=True)
    if not student:
        abort(404)
    with transaction():
        if student['user_id']:
            execute('DELETE FROM users WHERE id = %s', (student['user_id'],))
        execute('DELETE FROM students WHERE id = %s', (student_id,))
    log_activity('Deleted student', 'Students', student['student_id'])
    flash('Student record and linked account deleted.', 'success')
    return redirect(url_for('students.list_view'))


@students_bp.route('/<int:student_id>')
@staff_required
def profile(student_id):
    student = query(
        'SELECT s.*, d.name AS department_name, c.name AS course_name, u.username, u.last_login, u.status AS account_status '
        'FROM students s LEFT JOIN departments d ON d.id = s.department_id '
        'LEFT JOIN courses c ON c.id = s.course_id LEFT JOIN users u ON u.id = s.user_id '
        'WHERE s.id = %s', (student_id,), one=True)
    if not student:
        abort(404)
    attendance = query(
        'SELECT COUNT(*) AS total, '
        'SUM(CASE WHEN status = "present" THEN 1 ELSE 0 END) AS present FROM attendance WHERE student_id = %s',
        (student_id,), one=True)
    results = query(
        'SELECT r.*, s.name AS subject_name, e.name AS exam_name FROM results r '
        'LEFT JOIN subjects s ON s.id = r.subject_id LEFT JOIN examinations e ON e.id = r.examination_id '
        'WHERE r.student_id = %s ORDER BY r.created_at DESC LIMIT 12', (student_id,))
    enrollments = query(
        'SELECT e.*, c.name AS course_name FROM enrollments e JOIN courses c ON c.id = e.course_id '
        'WHERE e.student_id = %s ORDER BY e.academic_year DESC, e.semester DESC', (student_id,))
    fees = query('SELECT * FROM fees WHERE student_id = %s ORDER BY created_at DESC', (student_id,))
    return render_template('modules/students/profile.html', student=student, attendance=attendance,
                           results=results, enrollments=enrollments, fees=fees)


@students_bp.route('/<int:student_id>/enrollment/add', methods=['POST'])
@admin_required
def add_enrollment(student_id):
    course_id = request.form.get('course_id')
    semester = request.form.get('semester')
    year = request.form.get('academic_year') or current_academic_year()
    try:
        execute('INSERT INTO enrollments (student_id, course_id, semester, academic_year) VALUES (%s,%s,%s,%s)',
                (student_id, course_id, semester, year))
        flash('Semester enrollment added.', 'success')
    except Exception as exc:
        flash(f'Could not add enrollment: {exc}', 'error')
    return redirect(url_for('students.profile', student_id=student_id))


@students_bp.route('/<int:student_id>/status', methods=['POST'])
@admin_required
def toggle_status(student_id):
    student = query('SELECT status, user_id FROM students WHERE id = %s', (student_id,), one=True)
    if not student:
        abort(404)
    new = 'inactive' if student['status'] == 'active' else 'active'
    with transaction():
        execute('UPDATE students SET status = %s WHERE id = %s', (new, student_id))
        if student['user_id']:
            execute('UPDATE users SET status = %s WHERE id = %s', (new, student['user_id']))
    flash(f'Student status changed to {new}.', 'success')
    return redirect(url_for('students.profile', student_id=student_id))
