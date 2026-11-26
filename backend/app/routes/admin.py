"""Administration: accounts, and monitoring of projects and proposals."""

from dataclasses import dataclass

from litestar import get, put
from litestar.params import FromPath, FromQuery, JSONBody

from app import db
from app.db import DbRuleError
from app.routes.common import Conn, UserRequest, found
from app.security import require_roles

ADMIN_ONLY = [require_roles("admin")]

ACCOUNT_SELECT = """
    SELECT ua.account_id, ua.email, ua.role, ua.is_active, ua.created_at,
           COALESCE(f.full_name, c.organisation_name, c.contact_name, s.full_name, ua.email) AS display_name
      FROM UserAccount ua
      LEFT JOIN Freelancer f ON f.account_id = ua.account_id
      LEFT JOIN Client c     ON c.account_id = ua.account_id
      LEFT JOIN Staff s      ON s.account_id = ua.account_id
"""


@dataclass
class ActiveBody:
    is_active: bool


@get("/admin/accounts", guards=ADMIN_ONLY)
async def list_accounts(conn: Conn, role: FromQuery[str | None] = None, q: FromQuery[str | None] = None) -> list[dict]:
    where: list[str] = []
    params: list = []
    if role:
        where.append("ua.role = ?")
        params.append(role)
    if q and q.strip():
        where.append(
            "(LOWER(ua.email) LIKE ? OR "
            "LOWER(COALESCE(f.full_name, c.organisation_name, c.contact_name, s.full_name, '')) LIKE ?)"
        )
        pattern = f"%{q.strip().lower()}%"
        params += [pattern, pattern]
    where_sql = (" WHERE " + " AND ".join(where)) if where else ""
    return db.query(conn, ACCOUNT_SELECT + where_sql + " ORDER BY ua.role, ua.account_id", params)


@put("/admin/accounts/{account_id:int}/active", guards=ADMIN_ONLY)
async def set_account_active(account_id: FromPath[int], data: JSONBody[ActiveBody], request: UserRequest, conn: Conn) -> dict:
    """Activate or deactivate an account; A deactivated user is logged out"""
    found(db.query_one(conn, "SELECT account_id FROM UserAccount WHERE account_id = ?", (account_id,)), "Account")
    if account_id == request.user.account_id and not data.is_active:
        raise DbRuleError("You cannot deactivate your own account")

    with db.transaction(conn):
        db.execute(conn, "UPDATE UserAccount SET is_active = ? WHERE account_id = ?", (1 if data.is_active else 0, account_id))
    return db.query_one(conn, ACCOUNT_SELECT + " WHERE ua.account_id = ?", (account_id,))


handlers = [list_accounts, set_account_active]
