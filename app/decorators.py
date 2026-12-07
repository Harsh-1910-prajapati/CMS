"""Authentication and role-based access control decorators."""
from functools import wraps

from flask import abort, g, redirect, session, url_for


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not getattr(g, 'current_user', None):
            session['next_url'] = request_path()
            return redirect(url_for('auth.login'))
        return view(*args, **kwargs)
    return wrapped


def request_path():
    from flask import request
    if request.method == 'GET' and request.path != '/':
        return request.full_path.rstrip('?')
    return None


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if g.current_user['role'] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


admin_required = role_required('admin')
faculty_required = role_required('faculty')
student_required = role_required('student')
staff_required = role_required('admin', 'faculty')


def owns_student(student_id):
    """True when logged-in student owns the given student record."""
    return (g.current_user['role'] == 'admin'
            or (g.current_user['role'] == 'student'
                and g.current_user.get('student_id') == student_id))
