"""Student complaint management."""
from flask import abort, flash, g, redirect, request, session, url_for

from ..decorators import admin_required, login_required
from ..utils import log_activity
from ._crud import build_crud


def scope(req):
    user = g.current_user or {}
    if user.get('role') == 'student':
        return f'i.student_id = {int(user.get("student_id") or 0)}'
    return None


def before_save(form, values, files, record_id):
    user = g.current_user or {}
    if user.get('role') == 'student':
        values['student_id'] = user.get('student_id')
        values['status'] = 'open'
        values['admin_response'] = ''
    else:
        values['student_id'] = values.get('student_id') or None
    from datetime import datetime
    values['resolved_at'] = (datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                             if values.get('status') in ('resolved', 'closed') else None)
    return values


def before_delete(record):
    if (g.current_user or {}).get('role') != 'admin':
        abort(403)


cfg = {
    'title': 'Complaints', 'singular': 'Complaint', 'table': 'complaints',
    'order_by': 'i.created_at DESC',
    'search_columns': ['i.subject', 'i.description', 's.first_name', 's.last_name'],
    'select_sql': 'SELECT i.*, CONCAT(s.first_name, " ", s.last_name) AS student_name, s.student_id '
                  'FROM complaints i JOIN students s ON s.id = i.student_id WHERE {clause} ORDER BY i.created_at DESC',
    'count_sql': 'SELECT COUNT(*) AS total FROM complaints i JOIN students s ON s.id = i.student_id WHERE {clause}',
    'extra_where': scope,
    'columns': [
        ('subject', 'Complaint'), ('student_name', 'Student'), ('category', 'Category'),
        ('priority', 'Priority'), ('status', 'Status'), ('created_at', 'Filed On'),
    ],
    'filters': [
        {'name': 'status', 'column': 'i.status', 'label': 'Status', 'options': [
            ('open', 'Open'), ('in_progress', 'In Progress'),
            ('resolved', 'Resolved'), ('closed', 'Closed')]},
        {'name': 'category', 'column': 'i.category', 'label': 'Category', 'options': [
            ('academic', 'Academic'), ('hostel', 'Hostel'), ('library', 'Library'),
            ('fees', 'Fees'), ('faculty', 'Faculty'), ('other', 'Other')]},
    ],
    'fields': [
        {'name': 'subject', 'label': 'Subject', 'type': 'text', 'required': True, 'wide': True},
        {'name': 'student_id', 'label': 'Student', 'type': 'select', 'required': True,
         'options_query': 'SELECT id AS value, CONCAT(student_id, " - ", first_name, " ", last_name) AS label '
                          'FROM students WHERE status = "active" ORDER BY first_name'},
        {'name': 'category', 'label': 'Category', 'type': 'select', 'required': True,
         'options': [('academic', 'Academic'), ('hostel', 'Hostel'), ('library', 'Library'),
                     ('fees', 'Fees'), ('faculty', 'Faculty'), ('other', 'Other')]},
        {'name': 'priority', 'label': 'Priority', 'type': 'select', 'required': True,
         'options': [('low', 'Low'), ('medium', 'Medium'), ('high', 'High')]},
        {'name': 'description', 'label': 'Description', 'type': 'textarea', 'required': True, 'wide': True},
        {'name': 'admin_response', 'label': 'Official Response', 'type': 'textarea', 'wide': True,
         'admin_only': True},
        {'name': 'status', 'label': 'Status', 'type': 'select', 'required': True,
         'options': [('open', 'Open'), ('in_progress', 'In Progress'),
                     ('resolved', 'Resolved'), ('closed', 'Closed')], 'admin_only': True},
    ],
    'db_fields': ['student_id', 'subject', 'category', 'priority', 'description',
                  'admin_response', 'status', 'resolved_at'],
    'before_save': before_save,
    'before_delete': before_delete,
}

complaints_bp = build_crud('complaints', '/complaints', cfg, login_required, login_required)
