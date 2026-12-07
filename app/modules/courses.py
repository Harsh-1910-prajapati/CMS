"""Course and subject management."""
from flask import render_template

from ..db import query
from ..decorators import admin_required, staff_required
from ._crud import build_crud

course_cfg = {
    'title': 'Courses', 'singular': 'Course', 'table': 'courses',
    'order_by': 'name ASC',
    'search_columns': ['c.code', 'c.name', 'c.degree_type'],
    'columns': [
        ('code', 'Code'), ('name', 'Course'),
        ('degree_type', 'Degree Type'), ('duration_years', 'Duration (yrs)'),
        ('department_name', 'Department'),
    ],
    'select_sql': 'SELECT c.*, d.name AS department_name FROM courses c '
                  'LEFT JOIN departments d ON d.id = c.department_id WHERE {clause} ORDER BY c.name ASC',
    'count_sql': 'SELECT COUNT(*) AS total FROM courses c LEFT JOIN departments d ON d.id = c.department_id WHERE {clause}',
    'filters': [{'name': 'department_id', 'column': 'c.department_id', 'label': 'Department',
                 'options_query': 'SELECT id AS value, name AS label FROM departments ORDER BY name'}],
    'fields': [
        {'name': 'code', 'label': 'Course Code', 'type': 'text', 'required': True, 'placeholder': 'BCA'},
        {'name': 'name', 'label': 'Course Name', 'type': 'text', 'required': True, 'placeholder': 'Bachelor of Computer Applications'},
        {'name': 'degree_type', 'label': 'Degree Type', 'type': 'select', 'required': True,
         'options': [('Bachelor', 'Bachelor'), ('Master', 'Master'), ('Diploma', 'Diploma'), ('Certificate', 'Certificate')]},
        {'name': 'department_id', 'label': 'Department', 'type': 'select', 'required': True, 'digits': True,
         'options_query': 'SELECT id AS value, name AS label FROM departments ORDER BY name'},
        {'name': 'duration_years', 'label': 'Duration (Years)', 'type': 'number', 'required': True,
         'min': 1, 'max': 6, 'default': 3},
    ],
    'db_fields': ['code', 'name', 'degree_type', 'department_id', 'duration_years'],
    'unique': ['code'],
}

subject_cfg = {
    'title': 'Subjects', 'singular': 'Subject', 'table': 'subjects',
    'order_by': 'name ASC',
    'search_columns': ['s.code', 's.name'],
    'columns': [
        ('code', 'Code'), ('name', 'Subject'), ('course_name', 'Course'),
        ('semester', 'Sem'), ('credits', 'Credits'), ('subject_type', 'Type'),
    ],
    'select_sql': 'SELECT s.*, c.name AS course_name FROM subjects s '
                  'LEFT JOIN courses c ON c.id = s.course_id WHERE {clause} ORDER BY c.name, s.semester, s.name',
    'count_sql': 'SELECT COUNT(*) AS total FROM subjects s LEFT JOIN courses c ON c.id = s.course_id WHERE {clause}',
    'filters': [
        {'name': 'course_id', 'column': 's.course_id', 'label': 'Course',
         'options_query': 'SELECT id AS value, name AS label FROM courses ORDER BY name'},
        {'name': 'semester', 'column': 's.semester', 'label': 'Semester',
         'options': [(str(i), str(i)) for i in range(1, 9)]},
    ],
    'fields': [
        {'name': 'code', 'label': 'Subject Code', 'type': 'text', 'required': True, 'placeholder': 'CS301'},
        {'name': 'name', 'label': 'Subject Name', 'type': 'text', 'required': True},
        {'name': 'course_id', 'label': 'Course', 'type': 'select', 'required': True,
         'options_query': 'SELECT id AS value, name AS label FROM courses ORDER BY name'},
        {'name': 'department_id', 'label': 'Department', 'type': 'select', 'required': True,
         'options_query': 'SELECT id AS value, name AS label FROM departments ORDER BY name'},
        {'name': 'semester', 'label': 'Semester', 'type': 'select', 'required': True,
         'options': [(str(i), str(i)) for i in range(1, 9)]},
        {'name': 'credits', 'label': 'Credits', 'type': 'number', 'required': True, 'min': 1, 'max': 10, 'default': 3},
        {'name': 'subject_type', 'label': 'Subject Type', 'type': 'select', 'required': True,
         'options': [('theory', 'Theory'), ('practical', 'Practical'), ('elective', 'Elective')]},
    ],
    'db_fields': ['code', 'name', 'course_id', 'department_id', 'semester', 'credits', 'subject_type'],
    'unique': ['code'],
    'page_header_extra': 'Subjects are organised by course and semester.',
}

courses_bp = build_crud('courses', '/courses', course_cfg, staff_required, admin_required)
subjects_bp = build_crud('subjects', '/courses/subjects', subject_cfg, staff_required, admin_required)


@courses_bp.route('/overview')
@staff_required
def overview():
    """Combined course/subject overview used by the Courses & Subjects page."""
    stats = query(
        'SELECT (SELECT COUNT(*) FROM courses) AS courses, '
        '(SELECT COUNT(*) FROM subjects) AS subjects, '
        '(SELECT COUNT(*) FROM departments) AS departments', one=True
    )
    by_course = query(
        'SELECT c.id, c.name, c.code, COUNT(s.id) AS subject_count '
        'FROM courses c LEFT JOIN subjects s ON s.course_id = c.id '
        'GROUP BY c.id ORDER BY c.name'
    )
    return render_template('modules/courses_overview.html', stats=stats, by_course=by_course)
