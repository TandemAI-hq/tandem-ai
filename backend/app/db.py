"""Database access"""

import os
import re
import sqlite3
import sys
from contextlib import contextmanager
from datetime import date, datetime
from decimal import Decimal

from app import config


class DbRuleError(Exception):
    """A rule was broken"""


class NotOwnerError(DbRuleError):
    """Illegal access; tried to act on aother person's record"""


class NotFoundError(DbRuleError):
    """No data exists for request"""


# Connecting

def connect(path: str | None = None):
    """Open a database connection."""
    # check_same_thread=False: Each request gets its own connection
    conn = sqlite3.connect(path or config.DB_PATH, check_same_thread=False)
    # We need forteign keys, in sqlit we have to manually enable
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Running SQL

def query(conn, sql: str, params=()) -> list[dict]:
    """Run a SELECT and return every row as a dictionary."""
    cursor = conn.execute(sql, tuple(params))
    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()
    return [dict(zip(columns, row)) for row in rows]


def query_one(conn, sql: str, params=()) -> dict | None:
    """Run a SELECT and return the first row, or None when there is none."""
    rows = query(conn, sql, params)
    return rows[0] if rows else None


def execute(conn, sql: str, params=()) -> int:
    """Run an INSERT, UPDATE or DELETE. Returns the id of the inserted row for an INSERT, otherwise 0"""
    is_insert = sql.lstrip().upper().startswith("INSERT")
    try:
        cursor = conn.execute(sql, tuple(params))
    except Exception as error:  # the exception class depends on the engine
        translated = _translate_error(error)
        if translated is None:
            raise
        raise translated from error

    return cursor.lastrowid if is_insert else 0


# Turning database errors into readable messages

# Friendly messages for UNIQUE constraints
_UNIQUE_MESSAGES = {
    "UserAccount.email": "An account with this email already exists",
    "Proposal.project_id, Proposal.freelancer_id": "You have already submitted a proposal for this project",
    "Assignment.project_id": "This project already has an assigned freelancer",
    "Assignment.proposal_id": "This proposal has already been accepted",
    "Review.project_id, Review.direction": "You have already reviewed this project",
    "SkillCategory.category_name": "A category with this name already exists",
    "AISkill.skill_name": "A skill with this name already exists",
    "AIService.service_name": "A service with this name already exists",
}

def _translate_error(error: Exception) -> DbRuleError | None:
    """Turn a database error into a DbRuleError with a readable message.

    Returns None when the error is not a rule violation
    """
    if not isinstance(error, sqlite3.IntegrityError):
        return None

    message = str(error)
    if message.startswith("UNIQUE constraint failed: "):
        columns = message.removeprefix("UNIQUE constraint failed: ")
        return DbRuleError(_UNIQUE_MESSAGES.get(columns, "This record already exists"))
    if message.startswith("CHECK constraint failed"):
        return DbRuleError("One of the values is not allowed (" + message.split(": ")[-1] + ")")
    if message.startswith("FOREIGN KEY constraint failed"):
        return DbRuleError("This refers to a record that does not exist, or the record is still in use")
    if message.startswith("NOT NULL constraint failed"):
        return DbRuleError("A required value is missing (" + message.split(": ")[-1] + ")")
    # Anything else is the text of a RAISE(ABORT, 'SOMETHUNG') inside a trigger.
    return DbRuleError(message)


# Transactions

@contextmanager
def transaction(conn):
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    else:
        conn.commit()


# Small helpers for SQL that differs between engines

def paginate(sql: str, limit: int, offset: int = 0) -> str:
    """Add row limiting to a SELECT that already have an ORDER BY."""
    limit, offset = int(limit), int(offset)
    return f"{sql} LIMIT {limit} OFFSET {offset}"


def month_of(column: str) -> str:
    """SQL expression which gievs the month of a date"""
    return f"strftime('%Y-%m', {column})"


# Creating the SQLite database

SCHEMA_FILES = ["01_schema.sql", "02_triggers.sql", "03_views.sql"]
SEED_FILE = "04_seed.sql"


def init_db(path: str | None = None, seed: bool = True) -> None:
    """Create a new SQLite database by running the .sql files in order.    """
    path = path or config.DB_PATH
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if os.path.exists(path):
        os.remove(path)

    conn = connect(path)
    try:
        for name in SCHEMA_FILES + ([SEED_FILE] if seed else []):
            script = (config.SQLITE_SCRIPTS_DIR / name).read_text(encoding="utf-8")
            conn.executescript(script)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    if "--reset" in sys.argv:
        init_db()
        print(f"Database rebuilt with sample data at {config.DB_PATH}")
    else:
        print("Usage: uv run python -m app.db --reset")
