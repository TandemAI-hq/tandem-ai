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
    if config.DB_ENGINE == "mssql":
        return _connect_mssql()

    # check_same_thread=False: Each request gets its own connection
    conn = sqlite3.connect(path or config.DB_PATH, check_same_thread=False)
    # We need forteign keys, in sqlit we have to manually enable
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _connect_mssql():
    """Run `uv sync --extra mssql` to get the mssql driver"""
    import pyodbc

    return pyodbc.connect(config.MSSQL_CONNECTION_STRING)


# Running SQL

def query(conn, sql: str, params=()) -> list[dict]:
    """Run a SELECT and return every row as a dictionary."""
    cursor = conn.execute(sql, tuple(params))
    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()
    if config.DB_ENGINE == "mssql":
        return [dict(zip(columns, (_clean_value(value) for value in row))) for row in rows]
    return [dict(zip(columns, row)) for row in rows]


def query_one(conn, sql: str, params=()) -> dict | None:
    """Run a SELECT and return the first row, or None when there is none."""
    rows = query(conn, sql, params)
    return rows[0] if rows else None


def execute(conn, sql: str, params=()) -> int:
    """Run an INSERT, UPDATE or DELETE. Returns the id of the inserted row for an INSERT, otherwise 0"""
    is_insert = sql.lstrip().upper().startswith("INSERT")
    try:
        if config.DB_ENGINE == "mssql":
            return _execute_mssql(conn, sql, tuple(params), is_insert)
        cursor = conn.execute(sql, tuple(params))
    except Exception as error:  # the exception class depends on the engine
        translated = _translate_error(error)
        if translated is None:
            raise
        raise translated from error

    return (cursor.lastrowid or 0) if is_insert else 0


def _execute_mssql(conn, sql: str, params: tuple, is_insert: bool) -> int:
    """written for SQL Server"""
    if not is_insert:
        conn.execute(sql, params)
        return 0
    cursor = conn.execute(f"SET NOCOUNT ON; {sql}; SELECT CAST(SCOPE_IDENTITY() AS INT);", params)
    row = cursor.fetchone()
    return int(row[0]) if row and row[0] is not None else 0


def call_procedure(conn, sql: str, params=()) -> list[dict]:
    """
    Example
        rows = call_procedure(
            conn,
            "DECLARE @id INT; "
            "EXEC dbo.sp_record_payment @assignment_id=?, @amount=?, @method=?, @payment_id=@id OUTPUT; "
            "SELECT @id AS payment_id;",
            (assignment_id, amount, method),
        )
        payment_id = rows[0]["payment_id"]
    """
    try:
        return query(conn, "SET NOCOUNT ON; " + sql, params)
    except Exception as error:
        translated = _translate_error(error)
        if translated is None:
            raise
        raise translated from error


def _clean_value(value):
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, date):
        return value.isoformat()
    return value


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

# The same messages for SQL Server
_UNIQUE_MESSAGES_MSSQL = {
    "UQ_UserAccount_email": _UNIQUE_MESSAGES["UserAccount.email"],
    "UQ_Proposal_project_freelancer": _UNIQUE_MESSAGES["Proposal.project_id, Proposal.freelancer_id"],
    "UQ_Assignment_project": _UNIQUE_MESSAGES["Assignment.project_id"],
    "UQ_Assignment_proposal": _UNIQUE_MESSAGES["Assignment.proposal_id"],
    "UQ_Review_project_direction": _UNIQUE_MESSAGES["Review.project_id, Review.direction"],
    "UQ_SkillCategory_name": _UNIQUE_MESSAGES["SkillCategory.category_name"],
    "UQ_AISkill_name": _UNIQUE_MESSAGES["AISkill.skill_name"],
    "UQ_AIService_name": _UNIQUE_MESSAGES["AIService.service_name"],
}


def _translate_error(error: Exception) -> DbRuleError | None:
    """Turn a database error into a DbRuleError with a readable message.

    Returns None when the error is not a rule violation
    """
    if config.DB_ENGINE == "mssql":
        return _translate_mssql_error(error)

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


def _translate_mssql_error(error: Exception) -> DbRuleError | None:
    text = str(error)
    numbers = [int(n) for n in re.findall(r"\((\d+)\)", text)]
    if not numbers:
        return None
    number = numbers[0]
    # The readable part sits after the last ']' and before the '(number)'.
    message = text.split("]")[-1].split(f"({number})")[0].strip()

    if number in (2601, 2627):
        for constraint, friendly in _UNIQUE_MESSAGES_MSSQL.items():
            if constraint in text:
                return DbRuleError(friendly)
        return DbRuleError("This record already exists")
    if number == 547:
        return DbRuleError("One of the values is not allowed, or refers to a record that does not exist or is still in use")
    if number == 515:
        return DbRuleError("A required value is missing")
    if number == 50403:
        return NotOwnerError(message)
    if number == 50404:
        return NotFoundError(message)
    if 50000 <= number <= 50099:
        return DbRuleError(message)
    return None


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
    if config.DB_ENGINE == "mssql":
        return f"{sql} OFFSET {offset} ROWS FETCH NEXT {limit} ROWS ONLY"
    return f"{sql} LIMIT {limit} OFFSET {offset}"


def month_of(column: str) -> str:
    """SQL expression which gievs the month of a date"""
    if config.DB_ENGINE == "mssql":
        return f"FORMAT({column}, 'yyyy-MM')"
    return f"strftime('%Y-%m', {column})"


# Creating the SQLite database

SCHEMA_FILES = ["01_schema.sql", "02_triggers.sql", "03_views.sql"]
SEED_FILE = "04_seed.sql"


def init_db(path: str | None = None, seed: bool = True) -> None:
    """Create a new SQLite database by running the .sql files in order.    """
    if config.DB_ENGINE != "sqlite":
        raise RuntimeError("init_db only builds the SQLite database. For SQL Server run database/mssql/*.sql")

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
