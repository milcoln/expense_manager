import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import mysql.connector
from contextlib import contextmanager
from logging_setup import setup_logger
from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME

logger = setup_logger('db_helper')


@contextmanager
def get_db_cursor(commit=False):
    connection = mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        connection_timeout=10,
    )
    cursor = connection.cursor(dictionary=True)
    yield cursor
    if commit:
        connection.commit()
    cursor.close()
    connection.close()


# ──────────────────────────── AUTH ─────────────────────────────────────────

def create_user(username: str, hashed_password: str):
    logger.info(f"create_user called for username: {username}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute(
            "INSERT INTO users (username, hashed_password) VALUES (%s, %s)",
            (username, hashed_password)
        )
        return cursor.lastrowid


def get_user_by_username(username: str):
    logger.info(f"get_user_by_username called for: {username}")
    with get_db_cursor() as cursor:
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        return cursor.fetchone()


# ──────────────────────────── EXPENSES ─────────────────────────────────────

def fetch_expenses_for_date(expense_date, user_id: int):
    logger.info(f"fetch_expenses_for_date called with {expense_date}, user_id={user_id}")
    with get_db_cursor() as cursor:
        cursor.execute(
            "SELECT * FROM expenses WHERE expense_date = %s AND user_id = %s",
            (expense_date, user_id)
        )
        return cursor.fetchall()


def delete_expenses_for_date(expense_date, user_id: int):
    logger.info(f"delete_expenses_for_date called with {expense_date}, user_id={user_id}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute(
            "DELETE FROM expenses WHERE expense_date = %s AND user_id = %s",
            (expense_date, user_id)
        )


def insert_expense(expense_date, amount, category, notes, user_id: int):
    logger.info(f"insert_expense: date={expense_date}, amount={amount}, category={category}, user_id={user_id}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute(
            "INSERT INTO expenses (expense_date, amount, category, notes, user_id) VALUES (%s, %s, %s, %s, %s)",
            (expense_date, amount, category, notes, user_id)
        )


# ──────────────────────────── ANALYTICS ────────────────────────────────────

def fetch_expense_summary(start_date, end_date, user_id: int):
    logger.info(f"fetch_expense_summary: start={start_date} end={end_date} user_id={user_id}")
    with get_db_cursor() as cursor:
        cursor.execute(
            '''SELECT category, SUM(amount) AS total
               FROM expenses
               WHERE expense_date BETWEEN %s AND %s
                 AND user_id = %s
               GROUP BY category''',
            (start_date, end_date, user_id)
        )
        return cursor.fetchall()


def fetch_monthly_trend(start_date, end_date, user_id: int):
    """Return daily totals → used for the line chart in analytics."""
    logger.info(f"fetch_monthly_trend: start={start_date} end={end_date} user_id={user_id}")
    with get_db_cursor() as cursor:
        cursor.execute(
            '''SELECT expense_date AS date, SUM(amount) AS total
               FROM expenses
               WHERE expense_date BETWEEN %s AND %s
                 AND user_id = %s
               GROUP BY expense_date
               ORDER BY expense_date''',
            (start_date, end_date, user_id)
        )
        return cursor.fetchall()
