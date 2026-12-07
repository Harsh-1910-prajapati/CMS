"""Flask blueprints for every functional module of the ERP."""
from .assignments import assignments_bp
from .attendance import attendance_bp
from .complaints import complaints_bp
from .courses import courses_bp, subjects_bp
from .dashboard import dashboard_bp
from .departments import departments_bp
from .examinations import examinations_bp
from .events import events_bp
from .faculty import faculty_bp
from .fees import fees_bp
from .library import library_bp
from .notices import notices_bp
from .reports import reports_bp
from .settings import settings_bp
from .students import students_bp
from .timetable import timetable_bp

__all__ = [
    'assignments_bp', 'attendance_bp', 'complaints_bp', 'courses_bp', 'subjects_bp',
    'dashboard_bp', 'departments_bp', 'examinations_bp', 'events_bp', 'faculty_bp',
    'fees_bp', 'library_bp', 'notices_bp', 'reports_bp', 'settings_bp',
    'students_bp', 'timetable_bp',
]
