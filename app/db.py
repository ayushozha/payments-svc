"""Raw sqlite3. One connection, reset between tests. No ORM, no migrations."""

import os
import sqlite3

DB_PATH = os.environ.get("PAYMENTS_DB", ":memory:")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id      INTEGER PRIMARY KEY,
    role    TEXT NOT NULL DEFAULT 'customer'
);
CREATE TABLE IF NOT EXISTS payments (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id               INTEGER NOT NULL,
    amount                INTEGER NOT NULL,
    refundable            INTEGER NOT NULL,
    stripe_payment_intent TEXT,
    refunded              INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS refunds (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    payment_id       INTEGER NOT NULL,
    amount           INTEGER NOT NULL,
    stripe_refund_id TEXT
);
"""

_conn = None


def get_conn():
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        _conn.row_factory = sqlite3.Row
        _conn.executescript(SCHEMA)
        _conn.commit()
    return _conn


def reset():
    """Drop everything. Used by the test fixtures."""
    global _conn
    if _conn is not None:
        _conn.close()
        _conn = None
    if DB_PATH != ":memory:" and os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    get_conn()


# ------------------------------------------------------------------ users

def create_user(user_id=None, role="customer"):
    conn = get_conn()
    if user_id is None:
        cur = conn.execute("INSERT INTO users (role) VALUES (?)", (role,))
    else:
        cur = conn.execute(
            "INSERT OR REPLACE INTO users (id, role) VALUES (?, ?)", (user_id, role)
        )
    conn.commit()
    return get_user(user_id if user_id is not None else cur.lastrowid)


def get_user(user_id):
    return get_conn().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


# --------------------------------------------------------------- payments

def create_payment(user_id, amount, refundable, stripe_payment_intent=None):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO payments (user_id, amount, refundable, stripe_payment_intent)"
        " VALUES (?, ?, ?, ?)",
        (user_id, amount, refundable, stripe_payment_intent),
    )
    conn.commit()
    return get_payment(cur.lastrowid)


def get_payment(payment_id):
    return get_conn().execute(
        "SELECT * FROM payments WHERE id = ?", (payment_id,)
    ).fetchone()


def list_payments():
    return get_conn().execute("SELECT * FROM payments ORDER BY id").fetchall()


def payments_for_user(user_id):
    return get_conn().execute(
        "SELECT * FROM payments WHERE user_id = ? ORDER BY id", (user_id,)
    ).fetchall()


def mark_refunded(payment_id):
    conn = get_conn()
    conn.execute("UPDATE payments SET refunded = 1 WHERE id = ?", (payment_id,))
    conn.commit()


# ---------------------------------------------------------------- refunds

def create_refund(payment_id, amount, stripe_refund_id=None):
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO refunds (payment_id, amount, stripe_refund_id) VALUES (?, ?, ?)",
        (payment_id, amount, stripe_refund_id),
    )
    conn.commit()
    return get_conn().execute(
        "SELECT * FROM refunds WHERE id = ?", (cur.lastrowid,)
    ).fetchone()


def refunds_for_payment(payment_id):
    return get_conn().execute(
        "SELECT * FROM refunds WHERE payment_id = ? ORDER BY id", (payment_id,)
    ).fetchall()


def refunds_for_user(user_id):
    return get_conn().execute(
        "SELECT r.* FROM refunds r JOIN payments p ON p.id = r.payment_id"
        " WHERE p.user_id = ? ORDER BY r.id",
        (user_id,),
    ).fetchall()
