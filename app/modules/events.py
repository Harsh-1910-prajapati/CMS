"""College event management."""
from flask import g, session

from ..decorators import admin_required, login_required
from ._crud import build_crud


cfg = {
    'title': 'Events', 'singular': 'Event', 'table': 'events',
    'order_by': 'event_date ASC',
    'search_columns': ['title', 'description', 'venue', 'organizer'],
    'columns': [
        ('title', 'Event'), ('category', 'Category'), ('event_date', 'Date'),
        ('venue', 'Venue'), ('status', 'Status'),
    ],
    'filters': [
        {'name': 'category', 'label': 'Category', 'options': [
            ('academic', 'Academic'), ('cultural', 'Cultural'), ('sports', 'Sports'),
            ('workshop', 'Workshop'), ('holiday', 'Holiday')]},
        {'name': 'status', 'label': 'Status', 'options': [
            ('scheduled', 'Scheduled'), ('ongoing', 'Ongoing'),
            ('completed', 'Completed'), ('cancelled', 'Cancelled')]},
    ],
    'fields': [
        {'name': 'title', 'label': 'Event Title', 'type': 'text', 'required': True, 'wide': True},
        {'name': 'description', 'label': 'Description', 'type': 'textarea', 'wide': True},
        {'name': 'category', 'label': 'Category', 'type': 'select', 'required': True,
         'options': [('academic', 'Academic'), ('cultural', 'Cultural'), ('sports', 'Sports'),
                     ('workshop', 'Workshop'), ('holiday', 'Holiday')]},
        {'name': 'event_date', 'label': 'Start Date', 'type': 'date', 'required': True},
        {'name': 'end_date', 'label': 'End Date (optional)', 'type': 'date'},
        {'name': 'start_time', 'label': 'Start Time', 'type': 'time'},
        {'name': 'venue', 'label': 'Venue', 'type': 'text'},
        {'name': 'organizer', 'label': 'Organizer', 'type': 'text'},
        {'name': 'status', 'label': 'Status', 'type': 'select', 'required': True,
         'options': [('scheduled', 'Scheduled'), ('ongoing', 'Ongoing'),
                     ('completed', 'Completed'), ('cancelled', 'Cancelled')]},
    ],
    'db_fields': ['title', 'description', 'category', 'event_date', 'end_date',
                  'start_time', 'venue', 'organizer', 'status', 'created_by'],
}

events_bp = build_crud('events', '/events', cfg, login_required, admin_required)


def _set_author(form, values, files, record_id):
    if record_id is None:
        values['created_by'] = session.get('user_id')
    return values


# Attach before_save after blueprint creation (configuration object is shared).
cfg['before_save'] = _set_author
