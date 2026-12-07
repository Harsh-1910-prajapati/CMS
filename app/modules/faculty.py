"""Faculty management, subject allocation and schedules."""
from flask import (Blueprint, abort, flash, g, redirect, render_template, request,
                   url_for)
from werkzeug.security import generate_password_hash

from ..db import Pagination, execute, query, transaction
from ..decorators import admin_required, staff_required
from ..utils import current_academic_year, log_activity, next_code, save_upload, validate_form

faculty_bp = Blueprint('faculty', __name__, url_prefix='/faculty')

BASE_SELECT = (
    'SELECT f.*, d.name AS department_name, CONCAT(f.first_name, " ", f.last_name) AS full_name '
    'FROM faculty f LEFT JOIN departments d ON d.id = f.department_id '
)


@faculty_bp.route('/')
@staff_required
def list_view():
    where, params = ['1=1'], []
    q = request.args.get('q', '').strip()
    if q:
        where.append('(f.first_name LIKE %s OR f.last_name LIKE %s OR f.faculty_id LIKE %s OR f.email LIKE %s)')
        params.extend([f'%{q}%'] * 4)
    for field in ('department_id', 'designation', 'status'):
        value = request.args.get(field, '').strip()
        if value:
            where.append(f'f.{field} = %s')
            params.append(value)
    clause = ' AND '.join(where)
    page = Pagination(BASE_SELECT + ' WHERE ' + clause + ' ORDER BY f.created_at DESC',
                      'SELECT COUNT(*) AS total FROM faculty f WHERE ' + clause,
                      params, request.args.get('page', 1))
    return render_template('modules/faculty/list.html', page=page,
                           departments=query('SELECT id, name FROM departments ORDER BY name'))


def rules():
    return {
        'first_name': {'required': True, 'label': 'First name'},
        'last_name': {'required': True, 'label': 'Last name'},
        'email': {'required': True, 'email': True, 'label': 'Email address'},
        'phone': {'phone': True, 'label': 'Phone number'},
        'date_of_birth': {'date': True, 'label': 'Date of birth'},
        'join_date': {'date': True, 'label': 'Joining date'},
        'department_id': {'required': True, 'digits': True, 'label': 'Department'},
    }


def collect(form):
    fields = ['first_name', 'last_name', 'email', 'phone', 'gender', 'date_of_birth',
              'department_id', 'designation', 'qualification', 'join_date']
    return {f: (form.get(f) or '').strip() or None for f in fields}


@faculty_bp.route('/add', methods=['GET', 'POST'])
@admin_required
def add():
    values = {}
    if request.method == 'POST':
        values = collect(request.form)
        errors = validate_form(request.form, rules())
        if query('SELECT id FROM users WHERE email = %s', (values['email'],), one=True):
            errors.append('A user account with this email already exists.')
        photo_path = None
        photo = request.files.get('photo')
        if photo and photo.filename:
            try:
                photo_path = save_upload(photo, 'photos', {'png', 'jpg', 'jpeg', 'gif'}, 'faculty')
            except ValueError as exc:
                errors.append(str(exc))
        for e in errors:
            flash(e, 'error')
        if not errors:
            code = next_code('faculty', 'faculty_id', 'FAC')
            username = request.form.get('username', '').strip() or code.lower()
            if query('SELECT id FROM users WHERE username = %s', (username,), one=True):
                flash('That username is already taken.', 'error')
            else:
                try:
                    with transaction():
                        uid, _ = execute(
                            'INSERT INTO users (username, email, password_hash, role, full_name, phone, must_change_password) '
                            'VALUES (%s,%s,%s,%s,%s,%s,1)',
                            (username, values['email'], generate_password_hash('Faculty@123'), 'faculty',
                             f"{values['first_name']} {values['last_name']}", values['phone']))
                        execute(
                            'INSERT INTO faculty (faculty_id, user_id, first_name, last_name, email, phone, gender, '
                            'date_of_birth, department_id, designation, qualification, join_date, photo_path) '
                            'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                            (code, uid, values['first_name'], values['last_name'], values['email'],
                             values['phone'], values['gender'] or None, values['date_of_birth'] or None,
                             values['department_id'], values['designation'] or 'Assistant Professor',
                             values['qualification'], values['join_date'], photo_path))
                    log_activity('Added faculty', 'Faculty', code)
                    flash(f'Faculty {code} added. Default password: Faculty@123', 'success')
                    return redirect(url_for('faculty.list_view'))
                except Exception as exc:
                    flash(f'Could not add faculty: {exc}', 'error')
    return render_template('modules/faculty/form.html', values=values, record=None,
                           departments=query('SELECT id, name FROM departments ORDER BY name'))


@faculty_bp.route('/<int:faculty_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit(faculty_id):
    record = query('SELECT * FROM faculty WHERE id = %s', (faculty_id,), one=True)
    if not record:
        abort(404)
    values = dict(record)
    if request.method == 'POST':
        values.update(collect(request.form))
        errors = validate_form(request.form, rules())
        if query('SELECT id FROM faculty WHERE email = %s AND id <> %s', (values['email'], faculty_id), one=True):
            errors.append('Another faculty member uses this email address.')
        photo_path = record['photo_path']
        photo = request.files.get('photo')
        if photo and photo.filename:
            try:
                photo_path = save_upload(photo, 'photos', {'png', 'jpg', 'jpeg', 'gif'}, 'faculty')
            except ValueError as exc:
                errors.append(str(exc))
        for e in errors:
            flash(e, 'error')
        if not errors:
            with transaction():
                execute(
                    'UPDATE faculty SET first_name=%s,last_name=%s,email=%s,phone=%s,gender=%s,date_of_birth=%s,'
                    'department_id=%s,designation=%s,qualification=%s,join_date=%s,photo_path=%s WHERE id=%s',
                    (values['first_name'], values['last_name'], values['email'], values['phone'],
                     values['gender'] or None, values['date_of_birth'] or None, values['department_id'],
                     values['designation'], values['qualification'], values['join_date'], photo_path, faculty_id))
                if record['user_id']:
                    execute('UPDATE users SET full_name=%s, email=%s, phone=%s WHERE id=%s',
                            (f"{values['first_name']} {values['last_name']}", values['email'],
                             values['phone'], record['user_id']))
            log_activity('Updated faculty', 'Faculty', record['faculty_id'])
            flash('Faculty details updated.', 'success')
            return redirect(url_for('faculty.profile', faculty_id=faculty_id))
    return render_template('modules/faculty/form.html', values=values, record=record,
                           departments=query('SELECT id, name FROM departments ORDER BY name'))


@faculty_bp.route('/<int:faculty_id>/delete', methods=['POST'])
@admin_required
def delete(faculty_id):
    record = query('SELECT * FROM faculty WHERE id = %s', (faculty_id,), one=True)
    if not record:
        abort(404)
    with transaction():
        if record['user_id']:
            execute('DELETE FROM users WHERE id = %s', (record['user_id'],))
        execute('DELETE FROM faculty WHERE id = %s', (faculty_id,))
    log_activity('Deleted faculty', 'Faculty', record['faculty_id'])
    flash('Faculty record deleted.', 'success')
    return redirect(url_for('faculty.list_view'))


@faculty_bp.route('/<int:faculty_id>')
@staff_required
def profile(faculty_id):
    record = query(
        'SELECT f.*, d.name AS department_name, u.username, u.last_login FROM faculty f '
        'LEFT JOIN departments d ON d.id = f.department_id LEFT JOIN users u ON u.id = f.user_id '
        'WHERE f.id = %s', (faculty_id,), one=True)
    if not record:
        abort(404)
    # Faculty members may only open their own profile; admins may review any.
    if (g.current_user['role'] == 'faculty'
            and int(g.current_user.get('faculty_id') or 0) != int(faculty_id)):
        abort(403)
    assigned = query(
        'SELECT fs.semester, fs.academic_year, s.name AS subject_name, s.code AS subject_code, c.name AS course_name '
        'FROM faculty_subjects fs JOIN subjects s ON s.id = fs.subject_id '
        'LEFT JOIN courses c ON c.id = s.course_id WHERE fs.faculty_id = %s '
        'ORDER BY fs.academic_year DESC, fs.semester', (faculty_id,))
    schedule = query(
        'SELECT t.day_of_week, t.period, t.start_time, t.end_time, s.name AS subject_name, '
        'c.name AS course_name, t.classroom, t.semester FROM timetables t '
        'JOIN subjects s ON s.id = t.subject_id JOIN courses c ON c.id = t.course_id '
        'WHERE t.faculty_id = %s ORDER BY FIELD(t.day_of_week, "Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"), t.period',
        (faculty_id,))
    attendance = query('SELECT COUNT(*) AS total, SUM(status = "present") AS present '
                       'FROM faculty_attendance WHERE faculty_id = %s', (faculty_id,), one=True)
    return render_template('modules/faculty/profile.html', faculty=record, assigned=assigned,
                           schedule=schedule, attendance=attendance)


@faculty_bp.route('/<int:faculty_id>/subjects', methods=['GET', 'POST'])
@admin_required
def assign_subjects(faculty_id):
    faculty = query('SELECT * FROM faculty WHERE id = %s', (faculty_id,), one=True)
    if not faculty:
        abort(404)
    if request.method == 'POST':
        subject_id = request.form.get('subject_id')
        semester = request.form.get('semester')
        year = request.form.get('academic_year') or current_academic_year()
        try:
            execute('INSERT INTO faculty_subjects (faculty_id, subject_id, semester, academic_year) '
                    'VALUES (%s,%s,%s,%s)', (faculty_id, subject_id, semester, year))
            flash('Subject assigned to faculty.', 'success')
        except Exception as exc:
            flash(f'Could not assign subject: {exc}', 'error')
        return redirect(url_for('faculty.assign_subjects', faculty_id=faculty_id))
    assigned = query('SELECT fs.*, s.name AS subject_name, s.code FROM faculty_subjects fs '
                     'JOIN subjects s ON s.id = fs.subject_id WHERE fs.faculty_id = %s '
                     'ORDER BY fs.academic_year DESC', (faculty_id,))
    available = query('SELECT s.id, s.name, s.code, c.name AS course_name FROM subjects s '
                      'JOIN courses c ON c.id = s.course_id ORDER BY c.name, s.semester, s.name')
    return render_template('modules/faculty/assign_subjects.html', faculty=faculty,
                           assigned=assigned, available=available)


@faculty_bp.route('/<int:faculty_id>/subjects/<int:link_id>/remove', methods=['POST'])
@admin_required
def remove_subject(faculty_id, link_id):
    execute('DELETE FROM faculty_subjects WHERE id = %s AND faculty_id = %s', (link_id, faculty_id))
    flash('Subject allocation removed.', 'success')
    return redirect(url_for('faculty.assign_subjects', faculty_id=faculty_id))
