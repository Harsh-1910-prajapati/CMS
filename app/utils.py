"""Shared helpers: validation, security tokens, uploads, IDs, logging."""
import os
import re
import secrets
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

from flask import current_app, flash, g, request, session
from werkzeug.utils import secure_filename

from .db import execute, query

EMAIL_RE = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]{2,}$')
PHONE_RE = re.compile(r'^[0-9+\-() ]{7,20}$')


# ---------------------------------------------------------------------------
# Cross-site request forgery
# ---------------------------------------------------------------------------
def csrf_token():
    if '_csrf_token' not in session:
        session['_csrf_token'] = secrets.token_hex(24)
    return session['_csrf_token']


def check_csrf():
    if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
        supplied = request.form.get('csrf_token') or request.headers.get('X-CSRF-Token')
        expected = session.get('_csrf_token')
        if not expected or not supplied or not secrets.compare_digest(str(supplied), str(expected)):
            return False
    return True


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def required(form, *names):
    """Return a list of human-readable validation errors for required fields."""
    errors = []
    for name in names:
        value = (form.get(name) or '').strip()
        if not value:
            errors.append(f'{name.replace("_", " ").title()} is required.')
    return errors


def validate_form(form, rules):
    """rules: {field: {'required':bool,'email':bool,'phone':bool,'digits':bool,
                        'min':number,'max':number,'date':bool}}"""
    errors = []
    for field, rule in rules.items():
        value = (form.get(field) or '').strip()
        label = rule.get('label', field.replace('_', ' ').title())
        if rule.get('required') and not value:
            errors.append(f'{label} is required.')
            continue
        if not value:
            continue
        if rule.get('email') and not EMAIL_RE.match(value):
            errors.append(f'{label} must be a valid email address.')
        if rule.get('phone') and not PHONE_RE.match(value):
            errors.append(f'{label} must be a valid phone number.')
        if rule.get('digits') and not value.isdigit():
            errors.append(f'{label} must be a whole number.')
        try:
            if rule.get('min') is not None and Decimal(value) < Decimal(str(rule['min'])):
                errors.append(f'{label} must be at least {rule["min"]}.')
            if rule.get('max') is not None and Decimal(value) > Decimal(str(rule['max'])):
                errors.append(f'{label} must not exceed {rule["max"]}.')
        except (InvalidOperation, TypeError, ValueError):
            if 'min' in rule or 'max' in rule:
                errors.append(f'{label} must be a number.')
        if rule.get('date'):
            try:
                datetime.strptime(value, '%Y-%m-%d')
            except ValueError:
                errors.append(f'{label} must be a valid date.')
    return errors


def fail(errors):
    for error in errors:
        flash(error, 'error')
    return False


# ---------------------------------------------------------------------------
# Identifiers
# ---------------------------------------------------------------------------
def next_code(table, column, prefix, year=None):
    """Generate sequential human-readable IDs, e.g. STU-2026-0007."""
    year_part = str(year or date.today().year)
    like = f'{prefix}-{year_part}-%'
    row = query(
        f'SELECT {column} AS code FROM {table} WHERE {column} LIKE %s '
        f'ORDER BY {column} DESC LIMIT 1', (like,), one=True
    )
    number = 1
    if row and row['code']:
        try:
            number = int(str(row['code']).rsplit('-', 1)[1]) + 1
        except (ValueError, IndexError):
            number = 1
    return f'{prefix}-{year_part}-{number:04d}'


def receipt_number():
    today = date.today()
    prefix = f'RCP-{today.strftime("%Y%m%d")}'
    row = query('SELECT receipt_no AS code FROM payments WHERE receipt_no LIKE %s '
                'ORDER BY receipt_no DESC LIMIT 1', (prefix + '-%',), one=True)
    n = 1
    if row:
        try:
            n = int(str(row['code']).rsplit('-', 1)[1]) + 1
        except (ValueError, IndexError):
            n = 1
    return f'{prefix}-{n:04d}'


# ---------------------------------------------------------------------------
# File uploads
# ---------------------------------------------------------------------------
def save_upload(file_storage, folder, allowed=None, prefix='file'):
    """Save an uploaded file safely and return its relative static path."""
    if not file_storage or not file_storage.filename:
        return None
    allowed = allowed or {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
    ext = (file_storage.filename.rsplit('.', 1)[-1] or '').lower()
    if ext not in allowed:
        raise ValueError(f'Unsupported file type ".{ext}".')
    target_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], folder)
    os.makedirs(target_dir, exist_ok=True)
    name = f'{prefix}_{secrets.token_hex(8)}.{ext}'
    path = os.path.join(target_dir, name)
    file_storage.save(path)
    return f'uploads/{folder}/{name}'


# ---------------------------------------------------------------------------
# Academic helpers
# ---------------------------------------------------------------------------
def calculate_result(internal, external, max_marks=100):
    internal = Decimal(str(internal or 0))
    external = Decimal(str(external or 0))
    maximum = Decimal(str(max_marks or 100))
    total = internal + external
    pct = (total / maximum * 100) if maximum else Decimal(0)
    if pct >= 90:
        grade = 'A+'
    elif pct >= 80:
        grade = 'A'
    elif pct >= 70:
        grade = 'B+'
    elif pct >= 60:
        grade = 'B'
    elif pct >= 50:
        grade = 'C'
    elif pct >= 40:
        grade = 'D'
    else:
        grade = 'F'
    status = 'pass' if pct >= 40 else 'fail'
    return {
        'total_marks': float(total),
        'percentage': float(round(pct, 2)),
        'grade': grade,
        'status': status,
    }


def attendance_percentage(present, total):
    return round((present / total) * 100, 1) if total else 0.0


def log_activity(action, module, description=None):
    # g.current_user is refreshed from MySQL on every request, so activity
    # entries show the current name even immediately after a profile edit.
    user = getattr(g, 'current_user', None) or session.get('user') or {}
    try:
        execute(
            'INSERT INTO activities (user_id, user_name, action, module, description, ip_address) '
            'VALUES (%s, %s, %s, %s, %s, %s)',
            (user.get('id'), user.get('full_name'), action, module, description, request.remote_addr),
        )
    except Exception:
        current_app.logger.exception('Could not write activity log')


def current_academic_year():
    row = query('SELECT setting_value FROM system_settings WHERE setting_key = %s', ('academic_year',), one=True)
    return row['setting_value'] if row else '2026-27'


# ---------------------------------------------------------------------------
# College timezone (Asia/Kolkata, UTC+05:30)
# ---------------------------------------------------------------------------
# A fixed-offset timezone is used instead of zoneinfo/pytz because India has no
# daylight saving and this stays reliable on Windows where the tz database may
# be unavailable. All college-facing "today"/"now" values go through here so
# dashboards, attendance defaults and the data generator agree on the date.
COLLEGE_TZ = timezone(timedelta(hours=5, minutes=30))


def college_now():
    return datetime.now(COLLEGE_TZ).replace(tzinfo=None)


def college_today():
    return college_now().date()



# ---------------------------------------------------------------------------
# Presentation filters
# ---------------------------------------------------------------------------
def money(value):
    try:
        return f'\u20b9{decimal_format(value)}'
    except (TypeError, ValueError, InvalidOperation):
        return '\u20b9' + str(value or '0')


def decimal_format(value):
    try:
        return f'{Decimal(str(value)):,.2f}'
    except (TypeError, ValueError, InvalidOperation):
        return '0.00'


def date_fmt(value, fmt='%d %b %Y'):
    if not value:
        return '—'
    if isinstance(value, str):
        try:
            value = datetime.strptime(value[:19], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            try:
                value = datetime.strptime(value, '%Y-%m-%d')
            except ValueError:
                return value
    return value.strftime(fmt)


def time_fmt(value):
    if not value:
        return '—'
    return str(value)[:5]


def init_filters(app):
    app.jinja_env.filters['money'] = money
    app.jinja_env.filters['number2'] = decimal_format
    app.jinja_env.filters['date_fmt'] = date_fmt
    app.jinja_env.filters['time_fmt'] = time_fmt
