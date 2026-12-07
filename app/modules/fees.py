"""Fee records, manual payment capture, receipts and collection summaries."""
from datetime import date, datetime

from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, send_file, url_for)

from ..db import Pagination, execute, query, transaction
from ..decorators import admin_required, login_required
from ..utils import current_academic_year, log_activity, receipt_number, validate_form

fees_bp = Blueprint('fees', __name__, url_prefix='/fees')

BASE = ('SELECT f.*, s.student_id AS student_code, CONCAT(s.first_name, " ", s.last_name) AS student_name, '
        'c.name AS course_name FROM fees f JOIN students s ON s.id = f.student_id '
        'LEFT JOIN courses c ON c.id = s.course_id ')


@fees_bp.route('/')
@login_required
def index():
    if g.current_user['role'] == 'student':
        sid = int(g.current_user.get('student_id') or 0)
        rows = query(BASE + 'WHERE f.student_id = %s ORDER BY f.created_at DESC', (sid,))
        summary = query('SELECT COALESCE(SUM(amount), 0) AS total, COALESCE(SUM(paid_amount), 0) AS paid, '
                        'COALESCE(SUM(amount - paid_amount), 0) AS balance, '
                        'SUM(status IN ("pending","partial","overdue")) AS pending_count '
                        'FROM fees WHERE student_id = %s', (sid,), one=True)
        payments = query('SELECT p.*, f.semester, f.fee_type FROM payments p JOIN fees f ON f.id = p.fee_id '
                         'WHERE p.student_id = %s ORDER BY p.payment_date DESC LIMIT 10', (sid,))
        return render_template('modules/fees/my_fees.html', rows=rows, summary=summary, payments=payments)
    clause, params = ['1=1'], []
    for field in ('status', 'semester', 'academic_year'):
        value = request.args.get(field, '').strip()
        if value:
            clause.append(f'f.{field} = %s')
            params.append(value)
    if request.args.get('q'):
        clause.append('(s.first_name LIKE %s OR s.last_name LIKE %s OR s.student_id LIKE %s)')
        term = f"%{request.args['q']}%"
        params.extend([term, term, term])
    where = ' AND '.join(clause)
    page = Pagination(BASE + 'WHERE ' + where + ' ORDER BY f.created_at DESC',
                      'SELECT COUNT(*) AS total FROM fees f JOIN students s ON s.id = f.student_id WHERE ' + where,
                      params, request.args.get('page', 1))
    stats = query('SELECT COALESCE(SUM(amount),0) AS billed, COALESCE(SUM(paid_amount),0) AS collected, '
                  'COALESCE(SUM(amount-paid_amount),0) AS balance, '
                  'SUM(status = "pending") AS pending FROM fees', one=True)
    return render_template('modules/fees/index.html', page=page, stats=stats)


@fees_bp.route('/add', methods=['GET', 'POST'])
@admin_required
def add():
    if request.method == 'POST':
        sid = request.form.get('student_id')
        errors = validate_form(request.form, {
            'student_id': {'required': True, 'label': 'Student'},
            'semester': {'required': True, 'min': 1, 'max': 12, 'label': 'Semester'},
            'amount': {'required': True, 'min': 1, 'label': 'Amount'},
            'due_date': {'required': True, 'date': True, 'label': 'Due date'},
        })
        for e in errors:
            flash(e, 'error')
        if not errors:
            try:
                execute('INSERT INTO fees (student_id, semester, academic_year, fee_type, amount, due_date, status) '
                        'VALUES (%s,%s,%s,%s,%s,%s,%s)',
                        (sid, request.form['semester'], request.form['academic_year'] or current_academic_year(),
                         request.form.get('fee_type') or 'Tuition Fee', request.form['amount'],
                         request.form['due_date'], 'pending'))
                log_activity('Created fee record', 'Fees', f'Student #{sid}')
                flash('Fee record created.', 'success')
                return redirect(url_for('fees.index'))
            except Exception as exc:
                flash(f'Could not create fee record: {exc}', 'error')
    return render_template('modules/fees/form.html',
                           students=query('SELECT id, student_id, CONCAT(first_name," ",last_name) AS name '
                                          'FROM students WHERE status = "active" ORDER BY first_name'),
                           year=current_academic_year())


@fees_bp.route('/generate', methods=['GET', 'POST'])
@admin_required
def generate():
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        semester = request.form.get('semester')
        amount = request.form.get('amount')
        due = request.form.get('due_date')
        year = request.form.get('academic_year') or current_academic_year()
        fee_type = request.form.get('fee_type') or 'Tuition Fee'
        students = query('SELECT id FROM students WHERE course_id = %s AND semester = %s AND status = "active"',
                         (course_id, semester))
        created = 0
        for student in students:
            exists = query('SELECT id FROM fees WHERE student_id = %s AND semester = %s '
                           'AND academic_year = %s AND fee_type = %s',
                           (student['id'], semester, year, fee_type), one=True)
            if not exists:
                execute('INSERT INTO fees (student_id, semester, academic_year, fee_type, amount, due_date) '
                        'VALUES (%s,%s,%s,%s,%s,%s)',
                        (student['id'], semester, year, fee_type, amount, due))
                created += 1
        log_activity('Generated fee records', 'Fees', f'{created} records')
        flash(f'{created} fee records generated for {len(students)} students.', 'success')
        return redirect(url_for('fees.index'))
    return render_template('modules/fees/generate.html',
                           courses=query('SELECT id, name FROM courses ORDER BY name'),
                           year=current_academic_year())


@fees_bp.route('/<int:fee_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit(fee_id):
    fee = query(BASE + 'WHERE f.id = %s', (fee_id,), one=True)
    if not fee:
        abort(404)
    if request.method == 'POST':
        execute('UPDATE fees SET fee_type=%s, amount=%s, due_date=%s, semester=%s, academic_year=%s WHERE id=%s',
                (request.form.get('fee_type'), request.form.get('amount'), request.form.get('due_date'),
                 request.form.get('semester'), request.form.get('academic_year'), fee_id))
        flash('Fee record updated.', 'success')
        return redirect(url_for('fees.index'))
    return render_template('modules/fees/form.html', record=fee, students=[],
                           year=current_academic_year())


@fees_bp.route('/<int:fee_id>/delete', methods=['POST'])
@admin_required
def delete(fee_id):
    payments = query('SELECT COUNT(*) AS n FROM payments WHERE fee_id = %s', (fee_id,), one=True)
    if payments['n']:
        flash('This fee record has payments attached and cannot be deleted.', 'error')
    else:
        execute('DELETE FROM fees WHERE id = %s', (fee_id,))
        flash('Fee record deleted.', 'success')
    return redirect(url_for('fees.index'))


@fees_bp.route('/<int:fee_id>/pay', methods=['GET', 'POST'])
@admin_required
def pay(fee_id):
    fee = query(BASE + 'WHERE f.id = %s', (fee_id,), one=True)
    if not fee:
        abort(404)
    if request.method == 'POST':
        errors = validate_form(request.form, {
            'amount': {'required': True, 'min': 1, 'label': 'Amount'},
            'payment_date': {'required': True, 'date': True, 'label': 'Payment date'},
        })
        try:
            amount = float(request.form.get('amount') or 0)
        except ValueError:
            amount = 0
        balance = float(fee['amount']) - float(fee['paid_amount'])
        if amount > balance:
            errors.append(f'Amount cannot exceed the outstanding balance of \u20b9{balance:,.2f}.')
        if request.form.get('method') not in ('cash', 'upi', 'bank_transfer'):
            errors.append('Select a valid payment method.')
        for e in errors:
            flash(e, 'error')
        if not errors:
            rno = receipt_number()
            with transaction():
                execute('INSERT INTO payments (receipt_no, fee_id, student_id, amount, method, reference_no, '
                        'payment_date, recorded_by, notes) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                        (rno, fee_id, fee['student_id'], amount, request.form['method'],
                         request.form.get('reference_no') or None, request.form['payment_date'],
                         g.current_user['id'], request.form.get('notes') or None))
                execute('UPDATE fees SET paid_amount = paid_amount + %s, status = '
                        'CASE WHEN paid_amount + %s >= amount THEN "paid" '
                        'WHEN paid_amount + %s > 0 THEN "partial" ELSE status END WHERE id = %s',
                        (amount, amount, amount, fee_id))
            log_activity('Recorded payment', 'Fees', rno)
            flash(f'Payment recorded. Receipt {rno}.', 'success')
            return redirect(url_for('fees.payments'))
    return render_template('modules/fees/pay_form.html', fee=fee)


@fees_bp.route('/payments')
@login_required
def payments():
    clause, params = ['1=1'], []
    if g.current_user['role'] == 'student':
        clause.append('p.student_id = %s')
        params.append(int(g.current_user.get('student_id') or 0))
    if request.args.get('method'):
        clause.append('p.method = %s')
        params.append(request.args['method'])
    where = ' AND '.join(clause)
    sql = ('SELECT p.*, s.student_id AS student_code, CONCAT(s.first_name," ",s.last_name) AS student_name, '
           'u.full_name AS recorded_by_name FROM payments p JOIN students s ON s.id = p.student_id '
           'LEFT JOIN users u ON u.id = p.recorded_by WHERE ' + where + ' ORDER BY p.payment_date DESC, p.id DESC')
    page = Pagination(sql, 'SELECT COUNT(*) AS total FROM payments p WHERE ' + where,
                      params, request.args.get('page', 1))
    totals = query('SELECT COALESCE(SUM(amount),0) AS total FROM payments p WHERE ' + where, params, one=True)
    return render_template('modules/fees/payments.html', page=page, totals=totals)


@fees_bp.route('/payment/<int:payment_id>/receipt.pdf')
@login_required
def receipt_pdf(payment_id):
    payment = query('SELECT p.*, s.student_id AS student_code, CONCAT(s.first_name," ",s.last_name) AS student_name, '
                    'f.semester, f.academic_year, f.fee_type FROM payments p '
                    'JOIN students s ON s.id = p.student_id JOIN fees f ON f.id = p.fee_id '
                    'WHERE p.id = %s', (payment_id,), one=True)
    if not payment:
        abort(404)
    if g.current_user['role'] == 'student' and int(g.current_user.get('student_id') or 0) != payment['student_id']:
        abort(403)
    from ..services.pdf import receipt
    return send_file(receipt(payment), as_attachment=True,
                     download_name=f'receipt_{payment["receipt_no"]}.pdf', mimetype='application/pdf')
