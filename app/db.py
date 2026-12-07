"""MySQL connection management and small query helpers.

Every request receives one pooled connection. It is committed automatically
when the request succeeds and rolled back when an exception escapes, so
multi-statement operations are atomic unless a explicit transaction is used.
"""
from contextlib import contextmanager
from flask import g
from mysql.connector import Error, pooling


class Database:
    def __init__(self, app=None):
        self.pool = None
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        cfg = app.config
        self.pool = pooling.MySQLConnectionPool(
            pool_name='cms_erp_pool',
            pool_size=cfg['MYSQL_POOL_SIZE'],
            host=cfg['MYSQL_HOST'],
            port=cfg['MYSQL_PORT'],
            user=cfg['MYSQL_USER'],
            password=cfg['MYSQL_PASSWORD'],
            database=cfg['MYSQL_DATABASE'],
            charset=cfg['MYSQL_CHARSET'],
            autocommit=False,
            use_pure=True,
            connection_timeout=10,
        )
        app.teardown_appcontext(self._teardown)
        app.extensions['mysql'] = self

    def connection(self):
        if 'db_conn' not in g:
            g.db_conn = self.pool.get_connection()
        return g.db_conn

    def _teardown(self, exception=None):
        conn = g.pop('db_conn', None)
        if conn is None:
            return
        try:
            if exception is None:
                conn.commit()
            else:
                conn.rollback()
        finally:
            conn.close()


db = Database()


def get_db():
    return db.connection()


def query(sql, params=None, one=False):
    """Run a SELECT and return list of dicts (or a single dict / None)."""
    cursor = get_db().cursor(dictionary=True)
    try:
        cursor.execute(sql, tuple(params) if params is not None else ())
        rows = cursor.fetchall()
        return (rows[0] if rows else None) if one else rows
    finally:
        cursor.close()


def execute(sql, params=None):
    """Run INSERT/UPDATE/DELETE. Returns (lastrowid, affected_rows)."""
    cursor = get_db().cursor()
    try:
        cursor.execute(sql, tuple(params) if params is not None else ())
        return cursor.lastrowid, cursor.rowcount
    finally:
        cursor.close()


def executemany(sql, seq):
    cursor = get_db().cursor()
    try:
        cursor.executemany(sql, seq)
        return cursor.rowcount
    finally:
        cursor.close()


@contextmanager
def transaction():
    """Explicit transaction boundary (nested calls are harmless).

    With autocommit disabled, the SELECT in before_request() has already
    opened a transaction on this connection, so starting another one would
    raise "Transaction already in progress". Use the existing transaction as
    the boundary in that case and only commit at the outermost block.
    """
    conn = get_db()
    depth = getattr(g, 'tx_depth', 0)
    if depth == 0 and not conn.in_transaction:
        conn.start_transaction()
    g.tx_depth = depth + 1
    try:
        yield conn
    except Exception:
        conn.rollback()
        g.tx_depth = depth
        raise
    else:
        g.tx_depth = depth
        if depth == 0:
            conn.commit()


class Pagination:
    """Small SQL LIMIT/OFFSET paginator for table pages."""

    def __init__(self, select_sql, count_sql, params=None, page=1, per_page=12):
        params = list(params or [])
        total_row = query(count_sql, params, one=True)
        self.total = int(total_row['total']) if total_row else 0
        try:
            self.per_page = int(per_page) if per_page else 12
        except (TypeError, ValueError):
            self.per_page = 12
        self.per_page = min(max(self.per_page, 1), 100)
        self.pages = max(1, (self.total + self.per_page - 1) // self.per_page)
        try:
            self.page = int(page)
        except (TypeError, ValueError):
            self.page = 1
        self.page = min(max(self.page, 1), self.pages)
        self.offset = (self.page - 1) * self.per_page
        self.items = query(select_sql + ' LIMIT %s OFFSET %s', params + [self.per_page, self.offset])
        self.has_prev = self.page > 1
        self.has_next = self.page < self.pages
        self.start = self.offset + 1 if self.total else 0
        self.end = min(self.offset + self.per_page, self.total)

    def url_for_page(self, n):
        from flask import request
        args = request.args.to_dict()
        args['page'] = n
        return request.path + '?' + '&'.join(f'{k}={v}' for k, v in args.items())
