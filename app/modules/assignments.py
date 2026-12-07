"""Assignment management (faculty publish, students view)."""
from flask import g, session

from ..db import query
from ..decorators import staff_required, login_required
from ._crud import build_crud


def scope(req):
    user = g.current_user or {}
    if user.get('role') == 'student':
        sid = int(user.get('student_id') or 0)
        row = query('SELECT course_id, semester FROM students WHERE id = %s', (sid,), one=True) if sid else None
        if not row:
            return '1=0'
        return (f'a.course_id = {int(row["course_id"])} AND a.semester = {int(row["semester"])} '
                "AND a.status = 'published'")
    if user.get('role') == 'faculty':
        fid = int(user.get('faculty_id') or 0)
        return f'a.faculty_id = {fid}'
    return None


def before_save(form, values, files, record_id):
    if g.current_user and g.current_user['role'] == 'faculty' and record_id is None:
        values['faculty_id'] = g.current_user.get('faculty_id')
    return values


cfg = {
    'title': 'Assignments', 'singular': 'Assignment', 'table': 'assignments',
    'order_by': 'due_date DESC',
    'search_columns': ['title', 'description'],
    'extra_where': scope,
    'columns': [
        ('title', 'Assignment'), ('subject_name', 'Subject'), ('course_name', 'Course'),
        ('semester', 'Sem'), ('due_date', 'Due Date'), ('max_marks', 'Max Marks'),
    ],
    'select_sql': 'SELECT a.*, s.name AS subject_name, c.name AS course_name FROM assignments a '
                  'LEFT JOIN subjects s ON s.id = a.subject_id LEFT JOIN courses c ON c.id = a.course_id '
                  'WHERE {clause} ORDER BY a.due_date DESC',
    'count_sql': 'SELECT COUNT(*) AS total FROM assignments a WHERE {clause}',
    'filters': [
        {'name': 'subject_id', 'column': 'a.subject_id', 'label': 'Subject',
         'options_query': 'SELECT id AS value, name AS label FROM subjects ORDER BY name'},
        {'name': 'status', 'column': 'a.status', 'label': 'Status',
         'options': [('published', 'Published'), ('draft', 'Draft'), ('closed', 'Closed')]},
    ],
    'fields': [
        {'name': 'title', 'label': 'Assignment Title', 'type': 'text', 'required': True, 'wide': True},
        {'name': 'description', 'label': 'Instructions', 'type': 'textarea', 'wide': True},
        {'name': 'course_id', 'label': 'Course', 'type': 'select', 'required': True,
         'options_query': 'SELECT id AS value, name AS label FROM courses ORDER BY name'},
        {'name': 'subject_id', 'label': 'Subject', 'type': 'select', 'required': True,
         'options_query': 'SELECT id AS value, name AS label FROM subjects ORDER BY name'},
        {'name': 'faculty_id', 'label': 'Faculty', 'type': 'select', 'required': True,
         'options_query': 'SELECT id AS value, CONCAT(first_name, " ", last_name) AS label FROM faculty ORDER BY first_name'},
        {'name': 'semester', 'label': 'Semester', 'type': 'select', 'required': True,
         'options': [(str(i), str(i)) for i in range(1, 9)]},
        {'name': 'due_date', 'label': 'Due Date', 'type': 'date', 'required': True},
        {'name': 'max_marks', 'label': 'Maximum Marks', 'type': 'number', 'required': True,
         'min': 1, 'max': 1000, 'default': 100},
        {'name': 'status', 'label': 'Status', 'type': 'select', 'required': True,
         'options': [('published', 'Published'), ('draft', 'Draft'), ('closed', 'Closed')]},
    ],
    'db_fields': ['title', 'description', 'course_id', 'subject_id', 'faculty_id',
                  'semester', 'due_date', 'max_marks', 'status'],
    'before_save': before_save,
}

assignments_bp = build_crud('assignments', '/assignments', cfg, login_required, staff_required)
