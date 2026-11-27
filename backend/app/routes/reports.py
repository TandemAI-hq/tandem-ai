"""Reports for managers and admins"""

from datetime import date

from litestar import get
from litestar.params import FromPath, FromQuery

from app import db, procedures
from app.db import DbRuleError
from app.routes.common import Conn
from app.security import require_roles

REPORT_READERS = [require_roles("manager", "admin")]


@get("/reports/freelancers", guards=REPORT_READERS)
async def freelancer_report(conn: Conn) -> list[dict]:
    return db.query(conn, "SELECT * FROM vw_freelancer_project_summary ORDER BY total_earned DESC, full_name")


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


handlers = [freelancer_report, client_report, payment_report, service_report, monthly_revenue]
