"""Stored procedures and user-defined functions, written in Python.

Cuz SQLite has no procedures and no functions, every function here has a
twin with the SAME NAME, parameters and rules in mssql

All SQL in this file works in both SQLite and SQL Server.
"""

from datetime import date, datetime

from app import config
from app.db import (
    DbRuleError, NotFoundError, NotOwnerError,
    execute, month_of, query, query_one, transaction,
)

PAYMENT_METHODS = ("Card", "Bank Transfer", "PayPal")


def _today() -> str:
    return date.today().isoformat()


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _get_project(conn, project_id: int) -> dict:
    project = query_one(conn, "SELECT * FROM Project WHERE project_id = ?", (project_id,))
    if project is None:
        raise NotFoundError("Project not found")
    return project


# User-defined functions

def fn_platform_fee(amount: float) -> float:
    """The platform's fee on an amount (10%).    """
    return round(amount * config.PLATFORM_FEE_RATE, 2)


def fn_freelancer_avg_rating(conn, freelancer_id: int) -> float:
    """Average rating clients have given a freelancer; 0 when there are no reviews.    """
    row = query_one(
        conn,
        """
        SELECT COALESCE(AVG(r.rating * 1.0), 0) AS avg_rating
          FROM Review r
          JOIN Assignment a ON a.project_id = r.project_id
          JOIN Proposal p   ON p.proposal_id = a.proposal_id
         WHERE p.freelancer_id = ?
           AND r.direction = 'ClientToFreelancer'
        """,
        (freelancer_id,),
    )
    return round(float(row["avg_rating"]), 2)


def fn_freelancer_total_earnings(conn, freelancer_id: int) -> float:
    """What a freelancer has been paid so far, after the platform fee is taken off.    """
    row = query_one(
        conn,
        """
        SELECT COALESCE(SUM(a.amount_paid), 0) AS paid
          FROM Assignment a
          JOIN Proposal p ON p.proposal_id = a.proposal_id
         WHERE p.freelancer_id = ?
        """,
        (freelancer_id,),
    )
    return round(float(row["paid"]) * (1 - config.PLATFORM_FEE_RATE), 2)
