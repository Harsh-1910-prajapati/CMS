"""Login, logout, account security and self-service profile updates."""
from datetime import datetime

from flask import (Blueprint, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from .db import execute, query, transaction
from .decorators import login_required
from .utils import log_activity, save_upload, validate_form

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if g.current_user:
        return redirect(url_for('dashboard.home'))
    if request.method == 'POST':
        identity = (request.form.get('username') or '').strip()
        password = request.form.get('password') or ''
        user = query('SELECT * FROM users WHERE username = %s OR email = %s',
                     (identity, identity), one=True)
        if not user or not check_password_hash(user['password_hash'], password):
            flash('Invalid username or password.', 'error')
        elif user['status'] != 'active':
            flash('This account has been deactivated. Contact the administrator.', 'error')
        else:
            session.clear()
            session.permanent = True
            session['user_id'] = user['id']
            session['role'] = user['role']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            execute('UPDATE users SET last_login = %s WHERE id = %s', (datetime.now(), user['id']))
            log_activity('Signed in', 'Authentication', f'User {user["username"]}')
            flash(f'Welcome back, {user["full_name"]}.', 'success')
            if user['must_change_password']:
                return redirect(url_for('auth.change_password'))
            nxt = session.pop('next_url', None)
            return redirect(nxt or url_for('dashboard.home'))
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@auth_bp.route('/logout/', methods=['GET', 'POST'])
def logout():
    if g.current_user:
        log_activity('Signed out', 'Authentication', f'User {g.current_user["username"]}')
    session.clear()
    flash('You have been signed out.', 'info')
    return redirect(url_for('auth.login'))


def _person_for(user):
    """Fetch the linked personnel row for the signed-in user only."""
    if user['role'] == 'student':
        return query('SELECT s.*, d.name AS department_name, c.name AS course_name '
                     'FROM students s LEFT JOIN departments d ON d.id = s.department_id '
                     'LEFT JOIN courses c ON c.id = s.course_id WHERE s.user_id = %s',
                     (user['id'],), one=True)
    if user['role'] == 'faculty':
        return query('SELECT f.*, d.name AS department_name FROM faculty f '
                     'LEFT JOIN departments d ON d.id = f.department_id WHERE f.user_id = %s',
                     (user['id'],), one=True)
    return None


def _profile_extras(user, person):
    extra = [('Role', user['role'].title())]
    if not person:
        return extra
    if user['role'] == 'student':
        extra.extend([
            ('Student ID', person['student_id']), ('Department', person['department_name']),
            ('Course', person['course_name']), ('Semester', person['semester']),
            ('Academic Year', person['academic_year']), ('Admission Date', person['admission_date']),
            ('Guardian', person['guardian_name']), ('Guardian Phone', person['guardian_phone']),
        ])
    elif user['role'] == 'faculty':
        extra.extend([
            ('Faculty ID', person['faculty_id']), ('Department', person['department_name']),
            ('Designation', person['designation']), ('Qualification', person['qualification']),
            ('Joining Date', person['join_date']),
        ])
    return extra


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    # The route has no record ID: the only record that can ever be edited is
    # the account in the signed-in session.
    user_id = int(session['user_id'])
    user = query('SELECT * FROM users WHERE id = %s', (user_id,), one=True)
    if not user:
        session.clear()
        return redirect(url_for('auth.login'))
    person = _person_for(user)
    values = {
        'username': user['username'], 'full_name': user['full_name'],
        'email': user['email'], 'phone': user['phone'] or '',
    }

    if request.method == 'POST':
        values = {key: (request.form.get(key) or '').strip()
                  for key in ('username', 'full_name', 'email', 'phone')}
        errors = validate_form(request.form, {
            'username': {'required': True, 'label': 'Username'},
            'full_name': {'required': True, 'label': 'Full name'},
            'email': {'required': True, 'email': True, 'label': 'Email'},
            'phone': {'phone': True, 'label': 'Phone'},
        })
        duplicate = query('SELECT id FROM users WHERE (username = %s OR email = %s) AND id != %s',
                          (values['username'], values['email'], user_id), one=True)
        if duplicate:
            errors.append('That username or email address is already in use.')

        person_table = 'students' if user['role'] == 'student' else (
            'faculty' if user['role'] == 'faculty' else None)
        if person_table and person:
            person_email = query(f'SELECT id FROM {person_table} WHERE email = %s AND id != %s',
                                 (values['email'], person['id']), one=True)
            if person_email:
                errors.append('That email address is already used by another '
                              f'{user["role"]} record.')

        photo_path = None
        photo = request.files.get('photo')
        if photo and photo.filename and person_table and person:
            try:
                photo_path = save_upload(photo, 'photos', {'png', 'jpg', 'jpeg', 'gif'},
                                         user['role'])
            except ValueError as exc:
                errors.append(str(exc))

        for message in errors:
            flash(message, 'error')
        if not errors:
            first_name, _, last_name = values['full_name'].partition(' ')
            with transaction():
                execute('UPDATE users SET username=%s, full_name=%s, email=%s, phone=%s WHERE id=%s',
                        (values['username'], values['full_name'], values['email'],
                         values['phone'] or None, user_id))
                if person_table and person:
                    if photo_path:
                        execute(f'UPDATE {person_table} SET first_name=%s, last_name=%s, email=%s, '
                                'phone=%s, photo_path=%s WHERE id=%s',
                                (first_name, last_name, values['email'], values['phone'] or None,
                                 photo_path, person['id']))
                    else:
                        execute(f'UPDATE {person_table} SET first_name=%s, last_name=%s, email=%s, '
                                'phone=%s WHERE id=%s',
                                (first_name, last_name, values['email'], values['phone'] or None,
                                 person['id']))
            session['username'] = values['username']
            session['full_name'] = values['full_name']
            log_activity('Updated profile', 'Profile', values['username'])
            flash('Profile updated successfully.', 'success')
            return redirect(url_for('auth.profile'))
        # Re-fetch so the page keeps showing the stored values after a failed edit.
        user = query('SELECT * FROM users WHERE id = %s', (user_id,), one=True)

    return render_template('auth/profile.html', user=user, person=person,
                           extra=_profile_extras(user, person), values=values)


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        current = request.form.get('current_password') or ''
        new = request.form.get('new_password') or ''
        confirm = request.form.get('confirm_password') or ''
        user = query('SELECT password_hash FROM users WHERE id = %s', (session['user_id'],), one=True)
        errors = []
        if not check_password_hash(user['password_hash'], current):
            errors.append('Current password is incorrect.')
        if len(new) < 8:
            errors.append('New password must be at least 8 characters long.')
        if new != confirm:
            errors.append('New passwords do not match.')
        for e in errors:
            flash(e, 'error')
        if not errors:
            execute('UPDATE users SET password_hash = %s, must_change_password = 0 WHERE id = %s',
                    (generate_password_hash(new), session['user_id']))
            log_activity('Changed password', 'Authentication')
            flash('Password updated successfully.', 'success')
            return redirect(url_for('auth.profile'))
    return render_template('auth/change_password.html')
