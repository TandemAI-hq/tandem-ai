"""Reports for managers and admins"""

from datetime import date

from litestar import get
from litestar.params import FromPath, FromQuery

from app import db, procedures
from app.db import DbRuleError
from app.routes.common import Conn
from app.security import require_roles

REPORT_READERS = [require_roles("manager", "admin")]


@get("/reports/overview", guards=REPORT_READERS)
async def overview(conn: Conn) -> dict:
    """Headline and break downs for the reports page."""
    revenue = db.query_one(
        conn,
        "SELECT COALESCE(SUM(total_payments), 0) AS total, COALESCE(SUM(platform_revenue), 0) AS revenue, "
        "COALESCE(SUM(payment_count), 0) AS payments FROM vw_monthly_revenue",
    )
    outstanding = db.query_one(
        conn,
        "SELECT COALESCE(SUM(outstanding_amount), 0) AS total FROM vw_project_payment_summary "
        "WHERE project_status IN ('In Progress', 'Completed')",
    )
    counts = db.query_one(
        conn,
        "SELECT (SELECT COUNT(*) FROM Project) AS projects, (SELECT COUNT(*) FROM Freelancer) AS freelancers, "
        "(SELECT COUNT(*) FROM Client) AS clients, (SELECT COUNT(*) FROM Proposal) AS proposals",
    )
    return {
        "stats": [
            {"label": "Payment volume", "value": round(revenue["total"], 2), "kind": "money"},
            {"label": "Platform revenue", "value": round(revenue["revenue"], 2), "kind": "money"},
            {"label": "Outstanding payments", "value": round(outstanding["total"], 2), "kind": "money"},
            {"label": "Projects", "value": counts["projects"], "kind": "number"},
            {"label": "Proposals", "value": counts["proposals"], "kind": "number"},
            {"label": "Freelancers", "value": counts["freelancers"], "kind": "number"},
            {"label": "Clients", "value": counts["clients"], "kind": "number"},
        ],
        "projects_by_status": db.query(conn, "SELECT status, COUNT(*) AS count FROM Project GROUP BY status"),
        "proposals_by_status": db.query(conn, "SELECT status, COUNT(*) AS count FROM Proposal GROUP BY status"),
        "projects_by_category": db.query(
            conn,
            """
            SELECT sc.category_name, COUNT(p.project_id) AS count, COALESCE(SUM(p.budget), 0) AS total_budget
              FROM SkillCategory sc
              LEFT JOIN AIService s ON s.category_id = sc.category_id
              LEFT JOIN Project p   ON p.service_id = s.service_id
             GROUP BY sc.category_name
             ORDER BY COUNT(p.project_id) DESC, sc.category_name
            """,
        ),
        "top_freelancers": db.query(
            conn,
            db.paginate(
                "SELECT freelancer_id, full_name, projects_completed, total_earned, avg_rating "
                "FROM vw_freelancer_project_summary ORDER BY total_earned DESC, full_name",
                5,
            ),
        ),
    }


@get("/reports/freelancers", guards=REPORT_READERS)
async def freelancer_report(conn: Conn) -> list[dict]:
    return db.query(conn, "SELECT * FROM vw_freelancer_project_summary ORDER BY total_earned DESC, full_name")


@get("/reports/freelancers/{freelancer_id:int}", guards=REPORT_READERS)
async def single_freelancer_report(freelancer_id: FromPath[int], conn: Conn) -> dict:
    return procedures.sp_freelancer_report(conn, freelancer_id)


@get("/reports/clients", guards=REPORT_READERS)
async def client_report(conn: Conn) -> list[dict]:
    return db.query(conn, "SELECT * FROM vw_client_project_summary ORDER BY total_spent DESC, client_name")


@get("/reports/payments", guards=REPORT_READERS)
async def payment_report(conn: Conn) -> list[dict]:
    return db.query(conn, "SELECT * FROM vw_project_payment_summary ORDER BY project_id DESC")


@get("/reports/services", guards=REPORT_READERS)
async def service_report(conn: Conn) -> list[dict]:
    return db.query(conn, "SELECT * FROM vw_service_report ORDER BY project_count DESC, service_name")


@get("/reports/monthly-revenue", guards=REPORT_READERS)
async def monthly_revenue(conn: Conn) -> list[dict]:
    return db.query(conn, "SELECT * FROM vw_monthly_revenue ORDER BY revenue_month")


@get("/reports/revenue", guards=REPORT_READERS)
async def revenue_between(conn: Conn, date_from: FromQuery[str], date_to: FromQuery[str]) -> dict:
    """Revenue between two date"""
    try:
        start = date.fromisoformat(date_from)
        end = date.fromisoformat(date_to)
    except ValueError:
        raise DbRuleError("Dates must be real dates written as YYYY-MM-DD") from None
    if start > end:
        raise DbRuleError("The start date must not be after the end date")
    return procedures.sp_revenue_report(conn, start.isoformat(), end.isoformat())


handlers = [
    overview, freelancer_report, single_freelancer_report, client_report,
    payment_report, service_report, monthly_revenue, revenue_between,
]
