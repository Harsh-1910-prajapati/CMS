"""Notice board management."""
from datetime import datetime

from flask import g, session

from ..decorators import admin_required, login_required
from ..utils import save_upload
from ._crud import build_crud


def normalise_datetime(value, default=None):
    if not value:
        return default
    return value.replace('T', ' ')[:16]


def before_save(form, values, files, record_id):
    for key in ('published_at', 'expires_at'):
        if key in values:
            values[key] = normalise_datetime(values[key], datetime.now().strftime('%Y-%m-%d %H:%M') if key == 'published_at' else None)
    uploaded = files.get('attachment')
    if uploaded and uploaded.filename:
        try:
            values['attachment_path'] = save_upload(uploaded, 'attachments', prefix='notice')
        except ValueError as exc:
            flash_error(str(exc))
    if record_id is None:
        values['created_by'] = session.get('user_id')
    return values


def flash_error(message):
    from flask import flash
    flash(message, 'error')


def notice_scope(req):
    role = (g.current_user or {}).get('role')
    if role == 'student':
        return "audience IN ('all','students') AND status = 'published'"
    if role == 'faculty':
        return "audience IN ('all','faculty') AND status = 'published'"
    return None


cfg = {
    'title': 'Notices', 'singular': 'Notice', 'table': 'notices',
    'extra_where': notice_scope,
    'order_by': 'published_at DESC',
    'search_columns': ['title', 'content', 'category'],
    'columns': [
        ('title', 'Notice'), ('category', 'Category'),
        ('published_at', 'Published'), ('expires_at', 'Expires'), ('status', 'Status'),
    ],
    'filters': [
        {'name': 'category', 'label': 'Category', 'options': [
            ('general', 'General'), ('examination', 'Examination'), ('holiday', 'Holiday'),
            ('event', 'Event'), ('academic', 'Academic')]},
        {'name': 'status', 'label': 'Status', 'options': [
            ('published', 'Published'), ('draft', 'Draft'), ('archived', 'Archived')]},
    ],
    'fields': [
        {'name': 'title', 'label': 'Notice Title', 'type': 'text', 'required': True, 'wide': True},
        {'name': 'category', 'label': 'Category', 'type': 'select', 'required': True,
         'options': [('general', 'General'), ('examination', 'Examination'), ('holiday', 'Holiday'),
                     ('event', 'Event'), ('academic', 'Academic')]},
        {'name': 'audience', 'label': 'Audience', 'type': 'select', 'required': True,
         'options': [('all', 'Everyone'), ('students', 'Students only'), ('faculty', 'Faculty only')]},
        {'name': 'published_at', 'label': 'Publish Date & Time', 'type': 'datetime-local', 'required': True},
        {'name': 'expires_at', 'label': 'Expiry Date & Time', 'type': 'datetime-local'},
        {'name': 'content', 'label': 'Notice Content', 'type': 'textarea', 'required': True, 'wide': True},
        {'name': 'attachment', 'label': 'Attachment (optional)', 'type': 'file', 'wide': True},
        {'name': 'status', 'label': 'Status', 'type': 'select', 'required': True,
         'options': [('published', 'Published'), ('draft', 'Draft'), ('archived', 'Archived')]},
    ],
    'db_fields': ['title', 'category', 'audience', 'published_at', 'expires_at',
                  'content', 'attachment_path', 'status', 'created_by'],
}

notices_bp = build_crud('notices', '/notices', cfg, login_required, admin_required)
