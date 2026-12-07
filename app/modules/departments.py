"""Department management."""
from ..decorators import admin_required
from ._crud import build_crud

cfg = {
    'title': 'Departments', 'singular': 'Department', 'table': 'departments',
    'order_by': 'name ASC',
    'search_columns': ['code', 'name', 'hod_name'],
    'columns': [
        ('code', 'Code'), ('name', 'Department'), ('hod_name', 'Head of Department'),
        ('created_at', 'Created'),
    ],
    'fields': [
        {'name': 'code', 'label': 'Department Code', 'type': 'text', 'required': True, 'placeholder': 'CSE'},
        {'name': 'name', 'label': 'Department Name', 'type': 'text', 'required': True, 'placeholder': 'Computer Science & Engineering'},
        {'name': 'hod_name', 'label': 'Head of Department', 'type': 'text'},
        {'name': 'description', 'label': 'Description', 'type': 'textarea'},
    ],
    'db_fields': ['code', 'name', 'hod_name', 'description'],
    'unique': ['code'],
}

departments_bp = build_crud('departments', '/departments', cfg, admin_required, admin_required)
