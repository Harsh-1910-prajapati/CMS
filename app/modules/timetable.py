"""Class timetable management with scheduling-conflict prevention."""
from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)

from ..db import execute, query, transaction
from ..decorators import admin_required, login_required
from ..utils import current_academic_year, log_activity, validate_form

timetable_bp = Blueprint('timetable', __name__, url_prefix='/timetable')

DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
PERIODS = [(1, '09:00', '09:50'), (2, '09:50', '10:40'), (3, '10:50', '11:40'),
           (4, '11:40', '12:30'), (5, '13:30', '14:20'), (6, '14:20', '15:10'),
           (7, '15:10', '16:00')]
SLOT_FIELDS = ('course_id', 'department_id', 'semester', 'academic_year',
               'day_of_week', 'period', 'start_time', 'end_time',
               'subject_id', 'faculty_id', 'classroom')

# LEFT JOINs keep a slot visible even if a linked subject/faculty/course row
# was later removed. Missing labels are rendered as an em dash in the template.
BASE_SELECT = (
    'SELECT t.*, s.name AS subject_name, s.code AS subject_code, '
    'CONCAT(f.first_name, " ", f.last_name) AS faculty_name, '
    'c.name AS course_name, d.name AS department_name '
    'FROM timetables t '
    'LEFT JOIN subjects s ON s.id = t.subject_id '
    'LEFT JOIN faculty f ON f.id = t.faculty_id '
    'LEFT JOIN courses c ON c.id = t.course_id '
    'LEFT JOIN departments d ON d.id = t.department_id '
)
ORDER_BY = (' ORDER BY FIELD(t.day_of_week, "Monday", "Tuesday", "Wednesday", '
            '"Thursday", "Friday", "Saturday"), t.period, t.start_time, t.id')


def _options():
    """Lookup data shared by the timetable list and the add/edit forms."""
    return {
        'courses': query('SELECT id, name FROM courses ORDER BY name'),
        'departments': query('SELECT id, name FROM departments ORDER BY name'),
        'subjects': query('SELECT id, name, code FROM subjects ORDER BY name'),
        'faculty': query('SELECT id, CONCAT(first_name, " ", last_name) AS name '
                         'FROM faculty ORDER BY first_name, last_name'),
        'days': DAYS,
        'periods': PERIODS,
        'semesters': range(1, 9),
    }


def _student_selection():
    """Return the signed-in student's course/semester, if linked."""
    if g.current_user['role'] != 'student':
        return None
    return query('SELECT course_id, semester FROM students WHERE user_id = %s',
                 (g.current_user['id'],), one=True)


def _list_filters():
    """Build WHERE clause and the filter values passed back to the template."""
    filters = {
        'course_id': (request.args.get('course_id') or '').strip(),
        'semester': (request.args.get('semester') or '').strip(),
        'faculty_id': (request.args.get('faculty_id') or '').strip(),
        'day_of_week': (request.args.get('day_of_week') or '').strip(),
        'academic_year': (request.args.get('academic_year') or '').strip(),
    }
    where, params = ['1=1'], []
    for key, column in (('course_id', 't.course_id'), ('semester', 't.semester'),
                        ('faculty_id', 't.faculty_id'), ('day_of_week', 't.day_of_week'),
                        ('academic_year', 't.academic_year')):
        if filters[key]:
            where.append(f'{column} = %s')
            params.append(filters[key])

    # Students are always scoped to their own course and semester. Their
    # filter controls are disabled in the template, and query-string values
    # are ignored so they cannot inspect another class's timetable.
    student = _student_selection()
    if g.current_user['role'] == 'student':
        if not student:
            where.append('1=0')
        else:
            where.append('t.course_id = %s')
            where.append('t.semester = %s')
            params.extend([student['course_id'], student['semester']])
            filters['course_id'] = student['course_id']
            filters['semester'] = student['semester']
    return ' AND '.join(where), params, filters


@timetable_bp.route('/')
@login_required
def index():
    where, params, filters = _list_filters()
    rows = query(BASE_SELECT + 'WHERE ' + where + ORDER_BY, params)
    context = _options()
    context.update(rows=rows, filters=filters, course_id=filters['course_id'],
                   semester=filters['semester'], faculty_id=filters['faculty_id'],
                   day_of_week=filters['day_of_week'])
    return render_template('modules/timetable/index.html', **context)


def _submitted_values():
    return {field: (request.form.get(field) or '').strip() for field in SLOT_FIELDS}


def _validate_slot(values):
    errors = validate_form(request.form, {
        'course_id': {'required': True, 'label': 'Course'},
        'department_id': {'required': True, 'label': 'Department'},
        'semester': {'required': True, 'min': 1, 'max': 12, 'label': 'Semester'},
        'academic_year': {'required': True, 'label': 'Academic year'},
        'day_of_week': {'required': True, 'label': 'Day'},
        'period': {'required': True, 'min': 1, 'max': 12, 'label': 'Period'},
        'start_time': {'required': True, 'label': 'Start time'},
        'end_time': {'required': True, 'label': 'End time'},
        'subject_id': {'required': True, 'label': 'Subject'},
        'faculty_id': {'required': True, 'label': 'Faculty'},
        'classroom': {'required': True, 'label': 'Classroom'},
    })
    if values['day_of_week'] and values['day_of_week'] not in DAYS:
        errors.append('Please choose a valid day.')
    if values['start_time'] and values['end_time'] and values['start_time'] >= values['end_time']:
        errors.append('End time must be after start time.')
    return errors


def _conflict_error(values, exclude_id=None):
    """Return a human-readable clash message, or None when the slot is free."""
    exclude = ' AND id != %s' if exclude_id is not None else ''
    exclude_alias = ' AND t.id != %s' if exclude_id is not None else ''
    key = (values['course_id'], values['semester'], values['academic_year'],
           values['day_of_week'], values['period'])
    duplicate = query(
        'SELECT id FROM timetables WHERE course_id=%s AND semester=%s AND '
        'academic_year=%s AND day_of_week=%s AND period=%s' + exclude,
        key + ((exclude_id,) if exclude_id is not None else ()), one=True)
    if duplicate:
        return 'That class slot is already occupied.'

    faculty_key = (values['faculty_id'], values['day_of_week'], values['period'],
                   values['academic_year'])
    faculty_clash = query(
        'SELECT t.id, c.name AS course_name FROM timetables t '
        'JOIN courses c ON c.id=t.course_id '
        'WHERE t.faculty_id=%s AND t.day_of_week=%s AND t.period=%s '
        'AND t.academic_year=%s' + exclude_alias,
        faculty_key + ((exclude_id,) if exclude_id is not None else ()), one=True)
    if faculty_clash:
        return f'Faculty member is already assigned to {faculty_clash["course_name"]} in this period.'

    room_key = (values['classroom'], values['day_of_week'], values['period'],
                values['academic_year'])
    room_clash = query(
        'SELECT id FROM timetables WHERE classroom=%s AND day_of_week=%s '
        'AND period=%s AND academic_year=%s' + exclude,
        room_key + ((exclude_id,) if exclude_id is not None else ()), one=True)
    if room_clash:
        return 'That classroom is already booked in this period.'
    return None


@timetable_bp.route('/add', methods=['GET', 'POST'])
@admin_required
def add():
    error = None
    values = {field: '' for field in SLOT_FIELDS}
    if request.method == 'POST':
        values = _submitted_values()
        errors = _validate_slot(values)
        if not errors:
            error = _conflict_error(values)
        if not errors and not error:
            with transaction():
                execute(
                    'INSERT INTO timetables (course_id, department_id, semester, academic_year, '
                    'day_of_week, period, start_time, end_time, subject_id, faculty_id, classroom) '
                    'VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                    tuple(values[field] for field in SLOT_FIELDS))
            log_activity('Created timetable slot', 'Timetable', values['day_of_week'])
            flash('Timetable slot added.', 'success')
            return redirect(url_for('timetable.index'))
        for message in errors:
            flash(message, 'error')
        if error:
            flash(error, 'error')
    context = _options()
    context.update(values=values, record=None, year=current_academic_year())
    return render_template('modules/timetable/form.html', **context)


@timetable_bp.route('/<int:slot_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit(slot_id):
    slot = query('SELECT * FROM timetables WHERE id = %s', (slot_id,), one=True)
    if not slot:
        abort(404)
    values = dict(slot)
    if request.method == 'POST':
        values.update(_submitted_values())
        errors = _validate_slot(values)
        if not errors:
            error = _conflict_error(values, exclude_id=slot_id)
        else:
            error = None
        if not errors and not error:
            with transaction():
                execute(
                    'UPDATE timetables SET course_id=%s, department_id=%s, semester=%s, '
                    'academic_year=%s, day_of_week=%s, period=%s, start_time=%s, '
                    'end_time=%s, subject_id=%s, faculty_id=%s, classroom=%s WHERE id=%s',
                    tuple(values[field] for field in SLOT_FIELDS) + (slot_id,))
            log_activity('Updated timetable slot', 'Timetable', values['day_of_week'])
            flash('Timetable slot updated.', 'success')
            return redirect(url_for('timetable.index'))
        for message in errors:
            flash(message, 'error')
        if error:
            flash(error, 'error')
    context = _options()
    context.update(values=values, record=slot, year=slot['academic_year'])
    return render_template('modules/timetable/form.html', **context)


@timetable_bp.route('/<int:slot_id>/delete', methods=['POST'])
@admin_required
def delete(slot_id):
    slot = query('SELECT id FROM timetables WHERE id = %s', (slot_id,), one=True)
    if not slot:
        abort(404)
    with transaction():
        execute('DELETE FROM timetables WHERE id = %s', (slot_id,))
    log_activity('Deleted timetable slot', 'Timetable', f'Slot #{slot_id}')
    flash('Timetable slot removed.', 'success')
    return redirect(url_for('timetable.index'))


@timetable_bp.route('/faculty')
@login_required
def faculty_schedule():
    fid = request.args.get('faculty_id', type=int)
    if g.current_user['role'] == 'faculty':
        fid = int(g.current_user.get('faculty_id') or 0)
    rows = []
    if fid:
        rows = query(BASE_SELECT + 'WHERE t.faculty_id = %s' + ORDER_BY, (fid,))
    context = _options()
    context.update(rows=rows, faculty_id=fid)
    return render_template('modules/timetable/faculty.html', **context)
