"""College Management System application factory."""
import os
from datetime import datetime

from flask import Flask, g, redirect, render_template, request, session, url_for

from .config import Config
from .db import db, query
from .utils import csrf_token, check_csrf, init_filters

# Sidebar/navigation definition. Each entry maps to a real Flask endpoint.
NAV_ITEMS = [
    {'label': 'Dashboard', 'endpoint': 'dashboard.home', 'icon': 'grid', 'roles': ('admin', 'faculty', 'student')},
    {'label': 'Students', 'endpoint': 'students.list_view', 'icon': 'users', 'roles': ('admin', 'faculty')},
    {'label': 'Faculty', 'endpoint': 'faculty.list_view', 'icon': 'user-check', 'roles': ('admin',)},
    {'label': 'Departments', 'endpoint': 'departments.list_view', 'icon': 'building', 'roles': ('admin',)},
    {'label': 'Courses & Subjects', 'endpoint': 'courses.overview', 'icon': 'book-open', 'roles': ('admin', 'faculty')},
    {'label': 'Attendance', 'endpoint': 'attendance.index', 'icon': 'calendar-check', 'roles': ('admin', 'faculty', 'student')},
    {'label': 'Examinations', 'endpoint': 'examinations.index', 'icon': 'clipboard', 'roles': ('admin', 'faculty', 'student')},
    {'label': 'Fees & Payments', 'endpoint': 'fees.index', 'icon': 'wallet', 'roles': ('admin', 'student')},
    {'label': 'Timetable', 'endpoint': 'timetable.index', 'icon': 'calendar', 'roles': ('admin', 'faculty', 'student')},
    {'label': 'Notices', 'endpoint': 'notices.list_view', 'icon': 'bell', 'roles': ('admin', 'faculty', 'student')},
    {'label': 'Events', 'endpoint': 'events.list_view', 'icon': 'flag', 'roles': ('admin', 'faculty', 'student')},
    {'label': 'Library', 'endpoint': 'library.list_view', 'icon': 'library', 'roles': ('admin', 'faculty', 'student')},
    {'label': 'Complaints', 'endpoint': 'complaints.list_view', 'icon': 'message', 'roles': ('admin', 'student')},
    {'label': 'Reports', 'endpoint': 'reports.index', 'icon': 'chart', 'roles': ('admin', 'faculty')},
    {'label': 'Settings', 'endpoint': 'settings.index', 'icon': 'settings', 'roles': ('admin',)},
    {'label': 'Logout', 'endpoint': 'auth.logout', 'icon': 'logout', 'roles': ('admin', 'faculty', 'student')},
]


def create_app(config_class=Config):
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.config.from_object(config_class)
    config_class.init_app(app)
    db.init_app(app)
    init_filters(app)

    # ---- request lifecycle -------------------------------------------------
    @app.before_request
    def load_user_and_protect():
        g.current_user = None
        if request.endpoint != 'static':
            uid = session.get('user_id')
            if uid:
                user = query(
                    'SELECT u.*, s.id AS student_id, s.student_id AS student_code, '
                    's.photo_path AS student_photo, '
                    'f.id AS faculty_id, f.faculty_id AS faculty_code, '
                    'f.photo_path AS faculty_photo '
                    'FROM users u '
                    'LEFT JOIN students s ON s.user_id = u.id '
                    'LEFT JOIN faculty f ON f.user_id = u.id '
                    'WHERE u.id = %s', (uid,), one=True
                )
                if user and user['status'] == 'active':
                    g.current_user = dict(user)
                else:
                    session.clear()
            if not check_csrf():
                return render_template('errors/400.html', message='Your form session expired. Please reload the page and try again.'), 400

    @app.after_request
    def no_cache(response):
        if request.endpoint != 'static':
            response.headers['Cache-Control'] = 'no-store, must-revalidate'
        return response

    @app.context_processor
    def inject_globals():
        site = {}
        try:
            rows = query('SELECT setting_key, setting_value FROM system_settings')
            site = {r['setting_key']: r['setting_value'] for r in rows}
        except Exception:
            pass
        return {
            'current_user': getattr(g, 'current_user', None),
            'csrf_token': csrf_token,
            'nav_items': NAV_ITEMS,
            'site_settings': site,
            'academic_year': site.get('academic_year', '2026-27'),
            'now': datetime.now(),
        }

    # ---- blueprints --------------------------------------------------------
    from .auth import auth_bp
    from .modules import (dashboard_bp, students_bp, faculty_bp, departments_bp,
                          courses_bp, subjects_bp, attendance_bp, examinations_bp,
                          fees_bp, timetable_bp, notices_bp, events_bp, library_bp,
                          complaints_bp, reports_bp, settings_bp, assignments_bp)
    for bp in (auth_bp, dashboard_bp, students_bp, faculty_bp, departments_bp,
               courses_bp, subjects_bp, attendance_bp, examinations_bp, fees_bp,
               timetable_bp, notices_bp, events_bp, library_bp, complaints_bp,
               reports_bp, settings_bp, assignments_bp):
        app.register_blueprint(bp)

    # ---- error handlers ----------------------------------------------------
    @app.errorhandler(400)
    def bad_request(e):
        return render_template('errors/400.html', message=getattr(e, 'description', 'Bad request')), 400

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception('Unhandled server error: %s', e)
        try:
            query('SELECT 1')
        except Exception:
            pass
        return render_template('errors/500.html'), 500

    @app.route('/health')
    def health():
        query('SELECT 1')
        return {'status': 'ok', 'database': 'connected'}

    return app
