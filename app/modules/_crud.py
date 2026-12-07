"""Reusable, secure CRUD blueprint builder for straightforward modules.

Specialised modules (students, attendance, examinations, fees, timetable,
library transactions, reports) implement their own blueprints, while simple
reference/maintenance modules are declared here as configuration.
"""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..db import execute, query, Pagination
from ..decorators import login_required
from ..utils import fail, log_activity, save_upload, validate_form


def build_crud(name, url_prefix, cfg, view_decorator=None, edit_decorator=None):
    """Create a Blueprint with list, add, edit and delete routes."""
    bp = Blueprint(name, __name__, url_prefix=url_prefix)
    guard = view_decorator or login_required
    edit_guard = edit_decorator or guard
    table = cfg['table']
    pk = cfg.get('pk', 'id')

    def filters():
        result = {}
        for f in cfg.get('filters', []):
            value = request.args.get(f['name'], '').strip()
            if value:
                result[f['name']] = value
        return result

    def field_options(field):
        if field.get('options_query'):
            rows = query(field['options_query'])
            return [(r['value'], r['label']) for r in rows]
        return field.get('options', [])

    @bp.route('/')
    @guard
    def list_view():
        where, params = ['1=1'], []
        search = request.args.get('q', '').strip()
        if search and cfg.get('search_columns'):
            where.append('(' + ' OR '.join(f'CAST({c} AS CHAR) LIKE %s' for c in cfg['search_columns']) + ')')
            params.extend([f'%{search}%'] * len(cfg['search_columns']))
        active = filters()
        filter_defs = {f['name']: f for f in cfg.get('filters', [])}
        for name, value in active.items():
            column = filter_defs[name].get('column', name)
            where.append(f'{column} = %s')
            params.append(value)
        if cfg.get('extra_where'):
            extra = cfg['extra_where'](request)
            if extra:
                where.append(extra)
        clause = ' AND '.join(where)
        select = cfg['select_sql'].format(clause=clause) if cfg.get('select_sql') else (
            f'SELECT * FROM {table} WHERE {clause} ORDER BY {cfg.get("order_by", f"{pk} DESC")}')
        count = cfg['count_sql'].format(clause=clause) if cfg.get('count_sql') else (
            f'SELECT COUNT(*) AS total FROM {table} WHERE {clause}')
        page = Pagination(select, count, params, request.args.get('page', 1), request.args.get('per_page') or None)
        return render_template('modules/list.html', cfg=cfg, page=page, search=search,
                               active_filters=filters(), field_options=field_options)

    @bp.route('/add', methods=['GET', 'POST'])
    @edit_guard
    def add():
        values = {}
        if request.method == 'POST':
            values = {f['name']: (request.form.get(f['name']) or '').strip() for f in cfg['fields'] if f.get('name')}
            rules = {f['name']: f for f in cfg['fields'] if f.get('required') or f.get('email') or f.get('min') is not None}
            errors = validate_form(request.form, rules)
            if cfg.get('validate'):
                errors.extend(cfg['validate'](request.form, None))
            if cfg.get('unique'):
                for field in cfg['unique']:
                    row = query(f'SELECT {pk} FROM {table} WHERE {field} = %s', (values.get(field),), one=True)
                    if row:
                        errors.append(f'{field.replace("_", " ").title()} already exists.')
            if not fail(errors):
                try:
                    if cfg.get('before_save'):
                        values = cfg['before_save'](request.form, values, request.files, None)
                    columns = [k for k in values if k in cfg['db_fields']]
                    sql = f'INSERT INTO {table} ({", ".join(columns)}) VALUES ({", ".join(["%s"] * len(columns))})'
                    new_id, _ = execute(sql, [values[c] for c in columns])
                    log_activity('Created', cfg['title'], f"{cfg.get('singular', 'Record')} #{new_id}")
                    flash(f'{cfg.get("singular", "Record")} created successfully.', 'success')
                    return redirect(url_for(f'{name}.list_view'))
                except Exception as exc:
                    from flask import current_app
                    current_app.logger.exception('Create failed')
                    flash(f'Could not save record: {exc}', 'error')
        return render_template('modules/form.html', cfg=cfg, values=values, record=None,
                               field_options=field_options, form_action=url_for(f'{name}.add'))

    @bp.route('/<int:record_id>/edit', methods=['GET', 'POST'])
    @edit_guard
    def edit(record_id):
        record = query(f'SELECT * FROM {table} WHERE {pk} = %s', (record_id,), one=True)
        if not record:
            abort(404)
        values = dict(record)
        if request.method == 'POST':
            values.update({f['name']: (request.form.get(f['name']) or '').strip()
                           for f in cfg['fields'] if f.get('name')})
            rules = {f['name']: f for f in cfg['fields'] if f.get('required') or f.get('email') or f.get('min') is not None}
            errors = validate_form(request.form, rules)
            if cfg.get('validate'):
                errors.extend(cfg['validate'](request.form, record_id))
            if cfg.get('unique'):
                for field in cfg['unique']:
                    row = query(f'SELECT {pk} FROM {table} WHERE {field} = %s AND {pk} <> %s',
                                (values.get(field), record_id), one=True)
                    if row:
                        errors.append(f'{field.replace("_", " ").title()} already exists.')
            if not fail(errors):
                try:
                    if cfg.get('before_save'):
                        values = cfg['before_save'](request.form, values, request.files, record_id)
                    columns = [k for k in values if k in cfg['db_fields']]
                    sql = f'UPDATE {table} SET ' + ', '.join(f'{c} = %s' for c in columns) + f' WHERE {pk} = %s'
                    execute(sql, [values[c] for c in columns] + [record_id])
                    log_activity('Updated', cfg['title'], f"{cfg.get('singular', 'Record')} #{record_id}")
                    flash(f'{cfg.get("singular", "Record")} updated successfully.', 'success')
                    return redirect(url_for(f'{name}.list_view'))
                except Exception as exc:
                    from flask import current_app
                    current_app.logger.exception('Update failed')
                    flash(f'Could not save record: {exc}', 'error')
        return render_template('modules/form.html', cfg=cfg, values=values, record=record,
                               field_options=field_options,
                               form_action=url_for(f'{name}.edit', record_id=record_id))

    @bp.route('/<int:record_id>/delete', methods=['POST'])
    @edit_guard
    def delete(record_id):
        record = query(f'SELECT * FROM {table} WHERE {pk} = %s', (record_id,), one=True)
        if not record:
            abort(404)
        try:
            if cfg.get('before_delete'):
                cfg['before_delete'](record)
            execute(f'DELETE FROM {table} WHERE {pk} = %s', (record_id,))
            log_activity('Deleted', cfg['title'], f"{cfg.get('singular', 'Record')} #{record_id}")
            flash(f'{cfg.get("singular", "Record")} deleted.', 'success')
        except Exception as exc:
            flash(f'Could not delete record: {exc}. It may be referenced by other records.', 'error')
        return redirect(url_for(f'{name}.list_view'))

    return bp
