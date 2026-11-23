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


# Stored procedures: projects


def sp_register_project(conn, client_id: int, title: str, description: str, service_id: int,
                        budget: float, deadline: str, skill_ids: list[int]) -> int:
    """Create a project together with its required skills. Returns the new project_id.    """
    title = (title or "").strip()
    description = (description or "").strip()
    unique_skill_ids = skill_ids or []
    today = _today()

    if not title:
        raise DbRuleError("A project needs a title")
    if not description:
        raise DbRuleError("A project needs a description")
    if budget is None or budget <= 0:
        raise DbRuleError("The budget must be greater than zero")
        raise DbRuleError("The deadline must be a real date written as YYYY-MM-DD") from None
    if deadline <= today:
        raise DbRuleError("The deadline must be a date in the future")
    if not unique_skill_ids:
        raise DbRuleError("Choose at least one skill the project requires")
    if query_one(conn, "SELECT service_id FROM AIService WHERE service_id = ?", (service_id,)) is None:
        raise DbRuleError("The chosen service does not exist")

    with transaction(conn):
        project_id = execute(
            conn,
            "INSERT INTO Project (client_id, service_id, title, description, budget, posted_date, deadline, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, 'Open')",
            (client_id, service_id, title, description, round(budget, 2), today, deadline),
        )
        for skill_id in unique_skill_ids:
            if query_one(conn, "SELECT skill_id FROM AISkill WHERE skill_id = ?", (skill_id,)) is None:
                # Raising inside the transaction undoes the project insert above.
                raise DbRuleError("One of the chosen skills does not exist")
            execute(conn, "INSERT INTO ProjectSkill (project_id, skill_id) VALUES (?, ?)", (project_id, skill_id))
    return project_id
