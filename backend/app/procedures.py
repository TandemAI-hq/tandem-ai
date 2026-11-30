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


def fn_project_outstanding(conn, project_id: int) -> float:
    """Agreed amount minus what has been paid; 0 when nobody is assigned yet.    """
    row = query_one(
        conn,
        "SELECT agreed_amount, amount_paid FROM Assignment WHERE project_id = ?",
        (project_id,),
    )
    if row is None:
        return 0.0
    return round(row["agreed_amount"] - row["amount_paid"], 2)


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
    unique_skill_ids = sorted(set(skill_ids or []))
    today = _today()

    if not title:
        raise DbRuleError("A project needs a title")
    if not description:
        raise DbRuleError("A project needs a description")
    if budget is None or budget <= 0:
        raise DbRuleError("The budget must be greater than zero")
    # The deadline si] text, so make sure it really is a date
    # written in YYYY-MM-DD
    try:
        if len(deadline or "") != 10:
            raise ValueError
        deadline = date.fromisoformat(deadline).isoformat()
    except ValueError:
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


def sp_complete_project(conn, project_id: int, actor_role: str, actor_client_id: int | None) -> None:
    """Mark an in-progress project as Completed. Allowed for its client or an admin.
    """
    project = _get_project(conn, project_id)
    _check_can_manage_project(project, actor_role, actor_client_id)
    if project["status"] != "In Progress":
        raise DbRuleError("Only a project that is in progress can be completed")

    today = _today()
    with transaction(conn):
        execute(conn, "UPDATE Project SET status = 'Completed', completed_date = ? WHERE project_id = ?", (today, project_id))
        execute(conn, "UPDATE Assignment SET end_date = ? WHERE project_id = ?", (today, project_id))


def sp_cancel_project(conn, project_id: int, actor_role: str, actor_client_id: int | None) -> None:
    """Cancel a project.    """
    project = _get_project(conn, project_id)
    _check_can_manage_project(project, actor_role, actor_client_id)

    allowed = ("Open", "In Progress") if actor_role == "admin" else ("Open",)
    if project["status"] not in allowed:
        if actor_role == "admin":
            raise DbRuleError("A completed or cancelled project cannot be cancelled")
        raise DbRuleError("You can only cancel a project while it is open. Ask an administrator for help")

    with transaction(conn):
        execute(conn, "UPDATE Proposal SET status = 'Rejected' WHERE project_id = ? AND status = 'Pending'", (project_id,))
        execute(conn, "UPDATE Project SET status = 'Cancelled' WHERE project_id = ?", (project_id,))
        execute(conn, "UPDATE Assignment SET end_date = ? WHERE project_id = ? AND end_date IS NULL", (_today(), project_id))


def _check_can_manage_project(project: dict, actor_role: str, actor_client_id: int | None) -> None:
    """Admins may manage any project; a client their own"""
    if actor_role == "admin":
        return
    if actor_role != "client":
        raise NotOwnerError("Your account does not have access to this")
    if actor_client_id is None or project["client_id"] != actor_client_id:
        raise NotOwnerError("This project belongs to another client")


# Stored procedures: proposals

def sp_submit_proposal(conn, project_id: int, freelancer_id: int, bid_amount: float,
                       estimated_days: int, cover_letter: str) -> int:
    """Submit a freelancer's proposal for an open project. Returns the new proposal_id.    """
    _get_project(conn, project_id)
    if bid_amount is None or bid_amount <= 0:
        raise DbRuleError("The bid amount must be greater than zero")
    if estimated_days is None or estimated_days <= 0:
        raise DbRuleError("The estimated days must be greater than zero")

    with transaction(conn):
        return execute(
            conn,
            "INSERT INTO Proposal (project_id, freelancer_id, bid_amount, estimated_days, cover_letter, status, submitted_at) "
            "VALUES (?, ?, ?, ?, ?, 'Pending', ?)",
            (project_id, freelancer_id, round(bid_amount, 2), estimated_days, (cover_letter or "").strip(), _now()),
        )


def sp_accept_proposal(conn, proposal_id: int, client_id: int) -> int:
    """Accept a proposal: creates the assignment and returns its assignment_id.    """
    proposal = query_one(conn, "SELECT * FROM Proposal WHERE proposal_id = ?", (proposal_id,))
    if proposal is None:
        raise NotFoundError("Proposal not found")
    project = _get_project(conn, proposal["project_id"])

    if project["client_id"] != client_id:
        raise NotOwnerError("This project belongs to another client")
    if project["status"] != "Open":
        raise DbRuleError("A freelancer can only be selected while the project is open")
    if proposal["status"] != "Pending":
        raise DbRuleError("Only a pending proposal can be accepted")

    agreed_amount = proposal["bid_amount"]
    with transaction(conn):
        return execute(
            conn,
            "INSERT INTO Assignment (project_id, proposal_id, agreed_amount, platform_fee, start_date) "
            "VALUES (?, ?, ?, ?, ?)",
            (project["project_id"], proposal_id, agreed_amount, fn_platform_fee(agreed_amount), _today()),
        )


def sp_withdraw_proposal(conn, proposal_id: int, freelancer_id: int) -> None:
    """Withdraw a freelancer's own proposal while it is still Pending.    """
    proposal = query_one(conn, "SELECT * FROM Proposal WHERE proposal_id = ?", (proposal_id,))
    if proposal is None:
        raise NotFoundError("Proposal not found")
    if proposal["freelancer_id"] != freelancer_id:
        raise NotOwnerError("This proposal belongs to another freelancer")
    if proposal["status"] != "Pending":
        raise DbRuleError("Only a pending proposal can be withdrawn")

    with transaction(conn):
        execute(conn, "UPDATE Proposal SET status = 'Withdrawn' WHERE proposal_id = ?", (proposal_id,))


# Stored procedures: payments

def sp_record_payment(conn, assignment_id: int, amount: float, method: str) -> int:
    """Record a payment against an assignment. Returns the new payment_id.    """
    assignment = query_one(conn, "SELECT * FROM Assignment WHERE assignment_id = ?", (assignment_id,))
    if assignment is None:
        raise NotFoundError("Assignment not found")
    project = _get_project(conn, assignment["project_id"])

    if project["status"] not in ("In Progress", "Completed"):
        raise DbRuleError("Payments can only be recorded for projects that are in progress or completed")
    if method not in PAYMENT_METHODS:
        raise DbRuleError("The payment method must be one of: " + ", ".join(PAYMENT_METHODS))
    if amount is None or amount <= 0:
        raise DbRuleError("The payment amount must be greater than zero")

    amount = round(amount, 2)
    outstanding = fn_project_outstanding(conn, project["project_id"])
    if amount > outstanding:
        raise DbRuleError(
            f"A payment of {amount:.2f} is more than the outstanding amount of {outstanding:.2f}"
        )

    with transaction(conn):
        return execute(
            conn,
            "INSERT INTO Payment (assignment_id, amount, method, status, payment_date) "
            "VALUES (?, ?, ?, 'Completed', ?)",
            (assignment_id, amount, method, _now()),
        )


# Stored procedures: searching and reports

def sp_find_freelancers_by_skills(conn, project_id: int) -> list[dict]:
    """Active freelancers who have at least one of a project's required skills.    """
    _get_project(conn, project_id)
    required = query_one(conn, "SELECT COUNT(*) AS n FROM ProjectSkill WHERE project_id = ?", (project_id,))["n"]

    rows = query(
        conn,
        """
        SELECT f.freelancer_id, f.full_name, f.headline, f.hourly_rate,
               COUNT(*) AS matched_skills
          FROM Freelancer f
          JOIN UserAccount ua     ON ua.account_id = f.account_id
          JOIN FreelancerSkill fs ON fs.freelancer_id = f.freelancer_id
          JOIN ProjectSkill ps    ON ps.skill_id = fs.skill_id
         WHERE ps.project_id = ?
           AND ua.is_active = 1
         GROUP BY f.freelancer_id, f.full_name, f.headline, f.hourly_rate
        """,
        (project_id,),
    )
    for row in rows:
        row["required_skills"] = required
        row["avg_rating"] = fn_freelancer_avg_rating(conn, row["freelancer_id"])
    rows.sort(key=lambda r: (-r["matched_skills"], -r["avg_rating"], r["full_name"]))
    return rows


def sp_revenue_report(conn, date_from: str, date_to: str) -> dict:
    """Completed payments and platform revenue between two dates (both included).    """
    range_params = (date_from + " 00:00:00", date_to + " 23:59:59")
    rate = config.PLATFORM_FEE_RATE

    totals = query_one(
        conn,
        """
        SELECT COUNT(*) AS payment_count, COALESCE(SUM(amount), 0) AS total_payments
          FROM Payment
         WHERE status = 'Completed'
           AND payment_date >= ? AND payment_date <= ?
        """,
        range_params,
    )
    month = month_of("payment_date")
    months = query(
        conn,
        f"""
        SELECT {month} AS month, SUM(amount) AS total_payments
          FROM Payment
         WHERE status = 'Completed'
           AND payment_date >= ? AND payment_date <= ?
         GROUP BY {month}
         ORDER BY {month}
        """,
        range_params,
    )
    total = round(float(totals["total_payments"]), 2)
    return {
        "date_from": date_from,
        "date_to": date_to,
        "payment_count": totals["payment_count"],
        "total_payments": total,
        "platform_revenue": round(total * rate, 2),
        "by_month": [
            {
                "month": m["month"],
                "total_payments": round(float(m["total_payments"]), 2),
                "platform_revenue": round(float(m["total_payments"]) * rate, 2),
            }
            for m in months
        ],
    }


def sp_freelancer_report(conn, freelancer_id: int) -> dict:
    """Everything a manager needs to know about one freelancer.    """
    freelancer = query_one(
        conn,
        """
        SELECT f.*, ua.email, ua.is_active, ua.created_at
          FROM Freelancer f
          JOIN UserAccount ua ON ua.account_id = f.account_id
         WHERE f.freelancer_id = ?
        """,
        (freelancer_id,),
    )
    if freelancer is None:
        raise NotFoundError("Freelancer not found")

    summary = query_one(conn, "SELECT * FROM vw_freelancer_project_summary WHERE freelancer_id = ?", (freelancer_id,))
    skills = query(
        conn,
        """
        SELECT s.skill_id, s.skill_name, sc.category_name, fs.proficiency
          FROM FreelancerSkill fs
          JOIN AISkill s        ON s.skill_id = fs.skill_id
          JOIN SkillCategory sc ON sc.category_id = s.category_id
         WHERE fs.freelancer_id = ?
         ORDER BY sc.category_name, s.skill_name
        """,
        (freelancer_id,),
    )
    services = query(
        conn,
        """
        SELECT s.service_id, s.service_name, fs.price
          FROM FreelancerService fs
          JOIN AIService s ON s.service_id = fs.service_id
         WHERE fs.freelancer_id = ?
         ORDER BY s.service_name
        """,
        (freelancer_id,),
    )
    assignments = query(
        conn,
        """
        SELECT v.project_id, v.title, v.project_status, v.client_name,
               v.agreed_amount, v.amount_paid, v.outstanding_amount, v.payment_status
          FROM vw_project_payment_summary v
         WHERE v.freelancer_id = ?
         ORDER BY v.project_id DESC
        """,
        (freelancer_id,),
    )
    reviews = query(
        conn,
        """
        SELECT r.review_id, r.project_id, pr.title, r.rating, r.comment, r.created_at
          FROM Review r
          JOIN Project pr   ON pr.project_id = r.project_id
          JOIN Assignment a ON a.project_id = r.project_id
          JOIN Proposal p   ON p.proposal_id = a.proposal_id
         WHERE p.freelancer_id = ?
           AND r.direction = 'ClientToFreelancer'
         ORDER BY r.created_at DESC
        """,
        (freelancer_id,),
    )
    return {
        "freelancer": freelancer,
        "summary": summary,
        "skills": skills,
        "services": services,
        "assignments": assignments,
        "reviews": reviews,
    }
