"""Complaints and disputes.

Either side of a project can raise one. An admin reviews it
and state the outcome. Resolving does not change the project
or its payments.
"""

from dataclasses import dataclass
from datetime import datetime

from litestar import get, post, put
from litestar.params import FromPath, FromQuery, JSONBody

from app import db
from app.db import DbRuleError
from app.routes.common import Conn, UserRequest, forbid, found
from app.routes.projects import get_project_or_404, is_party
from app.security import require_roles

DISPUTE_STATUSES = ("Open", "Under Review", "Resolved", "Rejected")
CLOSED_STATUSES = ("Resolved", "Rejected")

DISPUTE_SELECT = """
    SELECT d.dispute_id, d.project_id, pr.title AS project_title, pr.status AS project_status,
           d.raised_by_account_id,
           COALESCE(f.full_name, c.organisation_name, c.contact_name, ua.email) AS raised_by_name,
           ua.role AS raised_by_role,
           d.subject, d.description, d.status, d.resolution_note,
           s.full_name AS resolved_by_name, d.created_at, d.resolved_at
      FROM Dispute d
      JOIN Project pr      ON pr.project_id = d.project_id
      JOIN UserAccount ua  ON ua.account_id = d.raised_by_account_id
      LEFT JOIN Freelancer f ON f.account_id = ua.account_id
      LEFT JOIN Client c     ON c.account_id = ua.account_id
      LEFT JOIN Staff s      ON s.staff_id = d.resolved_by_staff_id
"""


@dataclass
class DisputeBody:
    subject: str
    description: str


@dataclass
class DisputeUpdateBody:
    status: str
    resolution_note: str = ""


@post("/projects/{project_id:int}/disputes")
async def raise_dispute(project_id: FromPath[int], data: JSONBody[DisputeBody], request: UserRequest, conn: Conn) -> dict:
    project = get_project_or_404(conn, project_id)
    if not is_party(conn, project, request.user):
        forbid("Only the client and the assigned freelancer can raise a dispute on this project")
    if not data.subject.strip() or not data.description.strip():
        raise DbRuleError("A dispute needs a subject and a description")

    with db.transaction(conn):
        dispute_id = db.execute(
            conn,
            "INSERT INTO Dispute (project_id, raised_by_account_id, subject, description, status, created_at) "
            "VALUES (?, ?, ?, ?, 'Open', ?)",
            (project_id, request.user.account_id, data.subject.strip(), data.description.strip(),
             datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
    return {"dispute_id": dispute_id}


@get("/disputes/mine", guards=[require_roles("freelancer", "client")])
async def my_disputes(request: UserRequest, conn: Conn) -> list[dict]:
    """Disputes I raised and disputes on projects I am part of"""
    user = request.user
    if user.role == "client":
        mine = "pr.client_id = ?"
        value = user.client_id
    else:
        mine = ("EXISTS (SELECT 1 FROM Assignment a JOIN Proposal p ON p.proposal_id = a.proposal_id "
                "WHERE a.project_id = d.project_id AND p.freelancer_id = ?)")
        value = user.freelancer_id
    return db.query(
        conn,
        DISPUTE_SELECT + f" WHERE d.raised_by_account_id = ? OR {mine} ORDER BY d.created_at DESC",
        (user.account_id, value),
    )


@get("/admin/disputes", guards=[require_roles("admin")])
async def all_disputes(conn: Conn, status: FromQuery[str | None] = None) -> list[dict]:
    if status:
        return db.query(conn, DISPUTE_SELECT + " WHERE d.status = ? ORDER BY d.created_at DESC", (status,))
    return db.query(conn, DISPUTE_SELECT + " ORDER BY d.created_at DESC")


@put("/admin/disputes/{dispute_id:int}", guards=[require_roles("admin")])
async def update_dispute(dispute_id: FromPath[int], data: JSONBody[DisputeUpdateBody], request: UserRequest, conn: Conn) -> dict:
    found(db.query_one(conn, "SELECT dispute_id FROM Dispute WHERE dispute_id = ?", (dispute_id,)), "Dispute")
    note = data.resolution_note.strip()
    if data.status not in DISPUTE_STATUSES:
        raise DbRuleError("The status must be one of: " + ", ".join(DISPUTE_STATUSES))

    with db.transaction(conn):
        if data.status in CLOSED_STATUSES:
            if not note:
                raise DbRuleError("Write a resolution note explaining the outcome")
            db.execute(
                conn,
                "UPDATE Dispute SET status = ?, resolution_note = ?, resolved_by_staff_id = ?, resolved_at = ? "
                "WHERE dispute_id = ?",
                (data.status, note, request.user.staff_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), dispute_id),
            )
        else:
            # Re-opening clears the earlier outcome.
            db.execute(
                conn,
                "UPDATE Dispute SET status = ?, resolution_note = ?, resolved_by_staff_id = NULL, resolved_at = NULL "
                "WHERE dispute_id = ?",
                (data.status, note or None, dispute_id),
            )
    return db.query_one(conn, DISPUTE_SELECT + " WHERE d.dispute_id = ?", (dispute_id,))


handlers = [raise_dispute, my_disputes, all_disputes, update_dispute]
