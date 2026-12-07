"""Library books, issuing and returns."""
from datetime import date, datetime

from flask import abort, flash, redirect, render_template, request, session, url_for

from ..db import Pagination, execute, query, transaction
from ..decorators import admin_required, login_required
from ..utils import log_activity
from ._crud import build_crud


def before_save(form, values, files, record_id):
    # An empty ISBN must be stored as NULL so MySQL's unique index allows
    # multiple books without an ISBN.
    values['isbn'] = (values.get('isbn') or '').strip() or None
    qty = int(values.get('quantity') or 1)
    values['quantity'] = qty
    if record_id is None:
        values['available'] = qty
    else:
        old = query('SELECT quantity, available FROM library_books WHERE id = %s', (record_id,), one=True)
        if old:
            values['available'] = max(0, int(old['available']) + qty - int(old['quantity']))
            if values['available'] > qty:
                values['available'] = qty
    return values


cfg = {
    'title': 'Library', 'singular': 'Book', 'table': 'library_books',
    'order_by': 'title ASC',
    'search_columns': ['title', 'author', 'isbn', 'publisher', 'category'],
    'columns': [
        ('title', 'Title'), ('author', 'Author'), ('isbn', 'ISBN'),
        ('category', 'Category'), ('quantity', 'Copies'), ('available', 'Available'),
    ],
    'fields': [
        {'name': 'title', 'label': 'Book Title', 'type': 'text', 'required': True},
        {'name': 'author', 'label': 'Author', 'type': 'text', 'required': True},
        {'name': 'isbn', 'label': 'ISBN', 'type': 'text'},
        {'name': 'publisher', 'label': 'Publisher', 'type': 'text'},
        {'name': 'category', 'label': 'Category', 'type': 'text'},
        {'name': 'quantity', 'label': 'Number of Copies', 'type': 'number', 'required': True, 'min': 1, 'max': 999, 'default': 1},
        {'name': 'shelf_location', 'label': 'Shelf Location', 'type': 'text'},
    ],
    'db_fields': ['title', 'author', 'isbn', 'publisher', 'category', 'quantity', 'available', 'shelf_location'],
    'unique': ['isbn'],
    'before_save': before_save,
    'page_header_extra': 'Catalogue, issue and return operations.',
}

library_bp = build_crud('library', '/library', cfg, login_required, admin_required)


@library_bp.route('/issues')
@login_required
def issues():
    clause, params = ['1=1'], []
    if request.args.get('q'):
        clause.append('(s.first_name LIKE %s OR s.last_name LIKE %s OR b.title LIKE %s)')
        term = f"%{request.args['q']}%"
        params.extend([term, term, term])
    if request.args.get('status'):
        clause.append('i.status = %s')
        params.append(request.args['status'])
    sql = ('SELECT i.*, b.title AS book_title, b.author, '
           'CONCAT(s.first_name, " ", s.last_name) AS student_name, s.student_id '
           'FROM book_issues i JOIN library_books b ON b.id = i.book_id '
           'JOIN students s ON s.id = i.student_id WHERE ' + ' AND '.join(clause) +
           ' ORDER BY i.issue_date DESC, i.id DESC')
    count = ('SELECT COUNT(*) AS total FROM book_issues i JOIN library_books b ON b.id = i.book_id '
             'JOIN students s ON s.id = i.student_id WHERE ' + ' AND '.join(clause))
    page = Pagination(sql, count, params, request.args.get('page', 1))
    return render_template('modules/library_issues.html', page=page, today=date.today())


@library_bp.route('/issue', methods=['GET', 'POST'])
@admin_required
def issue_book():
    if request.method == 'POST':
        book_id = request.form.get('book_id')
        student_id = request.form.get('student_id')
        due = request.form.get('due_date')
        errors = []
        book = query('SELECT * FROM library_books WHERE id = %s', (book_id,), one=True)
        student = query('SELECT id FROM students WHERE id = %s', (student_id,), one=True)
        if not book:
            errors.append('Select a valid book.')
        elif int(book['available']) <= 0:
            errors.append('No copies of this book are currently available.')
        if not student:
            errors.append('Select a valid student.')
        try:
            due_date = datetime.strptime(due, '%Y-%m-%d').date()
            if due_date <= date.today():
                errors.append('Due date must be in the future.')
        except (ValueError, TypeError):
            errors.append('Enter a valid due date.')
        for e in errors:
            flash(e, 'error')
        if not errors:
            with transaction():
                execute('INSERT INTO book_issues (book_id, student_id, issue_date, due_date, status, issued_by) '
                        'VALUES (%s, %s, %s, %s, %s, %s)',
                        (book_id, student_id, date.today(), due, 'issued', session.get('user_id')))
                execute('UPDATE library_books SET available = available - 1 WHERE id = %s', (book_id,))
            log_activity('Issued book', 'Library', f"Book #{book_id} issued to student #{student_id}")
            flash('Book issued successfully.', 'success')
            return redirect(url_for('library.issues'))
    books = query('SELECT id, title, author, available FROM library_books WHERE available > 0 ORDER BY title')
    students = query('SELECT id, student_id, CONCAT(first_name, " ", last_name) AS name FROM students '
                     'WHERE status = "active" ORDER BY name')
    return render_template('modules/library_issue_form.html', books=books, students=students)


@library_bp.route('/<int:issue_id>/return', methods=['POST'])
@admin_required
def return_book(issue_id):
    issue = query('SELECT * FROM book_issues WHERE id = %s', (issue_id,), one=True)
    if not issue:
        abort(404)
    if issue['status'] != 'issued':
        flash('This book has already been returned.', 'error')
        return redirect(url_for('library.issues'))
    returned = date.today()
    due = issue['due_date']
    days_late = max(0, (returned - due).days)
    fine = days_late * 5
    with transaction():
        execute('UPDATE book_issues SET status = %s, return_date = %s, fine_amount = %s WHERE id = %s',
                ('returned', returned, fine, issue_id))
        execute('UPDATE library_books SET available = LEAST(quantity, available + 1) WHERE id = %s',
                (issue['book_id'],))
    log_activity('Returned book', 'Library', f'Issue #{issue_id} returned')
    flash(f'Book returned. Fine: \u20b9{fine}.' if fine else 'Book returned successfully.', 'success')
    return redirect(url_for('library.issues'))
