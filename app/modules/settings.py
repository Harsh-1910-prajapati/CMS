"""System settings and user/role administration."""
from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import generate_password_hash

from ..db import Pagination, execute, query
from ..decorators import admin_required
from ..utils import log_activity, validate_form

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')


@settings_bp.route('/')
@admin_required
def index():
    settings = {r['setting_key']: r['setting_value'] for r in query('SELECT * FROM system_settings')}
    users = query('SELECT id, username, full_name, email, role, status, last_login '
                  'FROM users ORDER BY role, full_name LIMIT 12')
    activities = query('SELECT a.*, u.username FROM activities a LEFT JOIN users u ON u.id=a.user_id '
                       'ORDER BY a.created_at DESC LIMIT 15')
    return render_template('modules/settings/index.html', settings=settings,
                           users=users, activities=activities)


@settings_bp.route('/save', methods=['POST'])
@admin_required
def save():
    keys = ('college_name', 'college_short_name', 'college_address', 'college_phone',
            'college_email', 'academic_year', 'current_semester', 'currency', 'session_start')
    for key in keys:
        if key in request.form:
            execute('INSERT INTO system_settings (setting_key, setting_value) VALUES (%s, %s) '
                    'ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value)',
                    (key, request.form[key].strip()))
    log_activity('Updated settings', 'Settings', 'College profile')
    flash('Settings saved.', 'success')
    return redirect(url_for('settings.index'))


@settings_bp.route('/users')
@admin_required
def users():
    clause, params = ['1=1'], []
    if request.args.get('q'):
        clause.append('(username LIKE %s OR full_name LIKE %s OR email LIKE %s)')
        term = f"%{request.args['q']}%"
        params.extend([term, term, term])
    if request.args.get('role'):
        clause.append('role = %s')
        params.append(request.args['role'])
    where = ' AND '.join(clause)
    page = Pagination('SELECT * FROM users WHERE ' + where + ' ORDER BY id DESC',
                      'SELECT COUNT(*) AS total FROM users WHERE ' + where,
                      params, request.args.get('page', 1))
    return render_template('modules/settings/users.html', page=page)


@settings_bp.route('/users/add', methods=['GET', 'POST'])
@admin_required
def add_user():
    values = {}
    if request.method == 'POST':
        values = {k: (request.form.get(k) or '').strip() for k in
                  ('username', 'full_name', 'email', 'phone', 'role', 'password')}
        errors = validate_form(request.form, {
            'username': {'required': True, 'label': 'Username'},
            'full_name': {'required': True, 'label': 'Full name'},
            'email': {'required': True, 'email': True, 'label': 'Email'},
            'password': {'required': True, 'label': 'Password'},
        })
        if len(values['password']) < 8:
            errors.append('Password must be at least 8 characters long.')
        for field in ('username', 'email'):
            if query(f'SELECT id FROM users WHERE {field} = %s', (values[field],), one=True):
                errors.append(f'{field.title()} is already in use.')
        for e in errors:
            flash(e, 'error')
        if not errors:
            execute('INSERT INTO users (username, email, password_hash, role, full_name, phone, must_change_password) '
                    'VALUES (%s,%s,%s,%s,%s,%s,1)',
                    (values['username'], values['email'], generate_password_hash(values['password']),
                     values['role'], values['full_name'], values['phone'] or None))
            log_activity('Created user', 'Settings', values['username'])
            flash('User account created.', 'success')
            return redirect(url_for('settings.users'))
    return render_template('modules/settings/user_form.html', values=values, record=None)


@settings_bp.route('/users/<int:user_id>/toggle', methods=['POST'])
@admin_required
def toggle_user(user_id):
    if user_id == int(session['user_id']):
        flash('You cannot deactivate your own account.', 'error')
        return redirect(url_for('settings.users'))
    user = query('SELECT status, username FROM users WHERE id = %s', (user_id,), one=True)
    if not user:
        abort(404)
    new = 'inactive' if user['status'] == 'active' else 'active'
    execute('UPDATE users SET status = %s WHERE id = %s', (new, user_id))
    log_activity('Changed user status', 'Settings', f'{user["username"]} -> {new}')
    flash(f'Account {user["username"]} is now {new}.', 'success')
    return redirect(url_for('settings.users'))


@settings_bp.route('/users/<int:user_id>/reset', methods=['GET', 'POST'])
@admin_required
def reset_password(user_id):
    user = query('SELECT id, username FROM users WHERE id = %s', (user_id,), one=True)
    if not user:
        abort(404)
    if request.method == 'POST':
        new = request.form.get('password') or ''
        if len(new) < 8:
            flash('Password must be at least 8 characters long.', 'error')
        elif new != request.form.get('confirm_password'):
            flash('Passwords do not match.', 'error')
        else:
            execute('UPDATE users SET password_hash = %s, must_change_password = 1 WHERE id = %s',
                    (generate_password_hash(new), user_id))
            log_activity('Reset password', 'Settings', user['username'])
            flash('Password reset. User must change it at next login.', 'success')
            return redirect(url_for('settings.users'))
    return render_template('modules/settings/reset_password.html', user=user)


@settings_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_user(user_id):
    if user_id == int(session['user_id']):
        flash('You cannot delete your own account.', 'error')
        return redirect(url_for('settings.users'))
    try:
        execute('DELETE FROM users WHERE id = %s', (user_id,))
        flash('User account deleted.', 'success')
    except Exception as exc:
        flash(f'Could not delete user: {exc}', 'error')
    return redirect(url_for('settings.users'))
