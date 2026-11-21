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


# Connecting

def connect(path: str | None = None):
    """Open a database connection."""
    conn = sqlite3.connect(path or config.DB_PATH)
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
