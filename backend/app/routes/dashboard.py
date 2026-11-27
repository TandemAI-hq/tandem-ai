"""The dashboard: a few headline numbers and recent projects for each role."""

from litestar import get

from app import db
from app.routes.common import Conn, UserRequest
from app.routes.projects import find_projects


def _stat(label: str, value, kind: str = "number") -> dict:
    """kind tells the UI how to display the value (number, money or rating)"""
    return {"label": label, "value": value, "kind": kind}


def _count(conn, sql: str, params=()) -> int:
    return db.query_one(conn, sql, params)["n"]


@get("/dashboard")
async def dashboard(request: UserRequest, conn: Conn) -> dict:
    user = request.user

    if user.role == "freelancer":
        row = db.query_one(conn, "SELECT * FROM vw_freelancer_project_summary WHERE freelancer_id = ?", (user.freelancer_id,))
        stats = [
            _stat("Proposals sent", row["proposals_sent"]),
            _stat("Projects won", row["projects_won"]),
            _stat("Projects completed", row["projects_completed"]),
            _stat("Total earned", row["total_earned"], "money"),
            _stat("Average rating", row["avg_rating"], "rating"),
        ]
        recent = find_projects(conn, ["p.status = 'Open'"], [], limit=5)["items"]
        recent_title = "Newest open projects"

    elif user.role == "client":
        row = db.query_one(conn, "SELECT * FROM vw_client_project_summary WHERE client_id = ?", (user.client_id,))
        stats = [
            _stat("Projects posted", row["total_projects"]),
            _stat("Open", row["open_projects"]),
            _stat("In progress", row["in_progress_projects"]),
            _stat("Completed", row["completed_projects"]),
            _stat("Total spent", row["total_spent"], "money"),
        ]
        recent = find_projects(conn, ["p.client_id = ?"], [user.client_id], limit=5)["items"]
        recent_title = "Your latest projects"

    elif user.role == "admin":
        stats = [
            _stat("Active accounts", _count(conn, "SELECT COUNT(*) AS n FROM UserAccount WHERE is_active = 1")),
            _stat("Open projects", _count(conn, "SELECT COUNT(*) AS n FROM Project WHERE status = 'Open'")),
            _stat("Projects in progress", _count(conn, "SELECT COUNT(*) AS n FROM Project WHERE status = 'In Progress'")),
            _stat("Pending proposals", _count(conn, "SELECT COUNT(*) AS n FROM Proposal WHERE status = 'Pending'")),
            _stat("Disputes to handle", _count(conn, "SELECT COUNT(*) AS n FROM Dispute WHERE status IN ('Open', 'Under Review')")),
        ]
        recent = find_projects(conn, [], [], limit=5)["items"]
        recent_title = "Latest projects"

    else:  # manager
        revenue = db.query_one(
            conn,
            "SELECT COALESCE(SUM(total_payments), 0) AS total, COALESCE(SUM(platform_revenue), 0) AS revenue "
            "FROM vw_monthly_revenue",
        )
        stats = [
            _stat("Total projects", _count(conn, "SELECT COUNT(*) AS n FROM Project")),
            _stat("Completed projects", _count(conn, "SELECT COUNT(*) AS n FROM Project WHERE status = 'Completed'")),
            _stat("Payment volume", round(revenue["total"], 2), "money"),
            _stat("Platform revenue", round(revenue["revenue"], 2), "money"),
            _stat("Freelancers", _count(conn, "SELECT COUNT(*) AS n FROM Freelancer")),
        ]
        recent = find_projects(conn, [], [], limit=5)["items"]
        recent_title = "Latest projects"

    return {"stats": stats, "recent_title": recent_title, "recent_projects": recent}


handlers = [dashboard]
