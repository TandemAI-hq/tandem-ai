"""Assignments and payments."""

from dataclasses import dataclass

from litestar import get, post
from litestar.params import FromPath, JSONBody

from app import config, db, procedures
from app.routes.common import Conn, UserRequest, forbid, found
from app.security import require_roles

# Every payment with the project and people it belongs to.
PAYMENT_SELECT = """
    SELECT pay.payment_id, pay.assignment_id, pay.amount, pay.method, pay.status, pay.payment_date,
           pr.project_id, pr.title,
           c.client_id, COALESCE(c.organisation_name, c.contact_name) AS client_name,
           f.freelancer_id, f.full_name AS freelancer_name
      FROM Payment pay
      JOIN Assignment a ON a.assignment_id = pay.assignment_id
      JOIN Project pr   ON pr.project_id = a.project_id
      JOIN Client c     ON c.client_id = pr.client_id
      JOIN Proposal p   ON p.proposal_id = a.proposal_id
      JOIN Freelancer f ON f.freelancer_id = p.freelancer_id
"""


@dataclass
class PaymentBody:
    amount: float
    method: str          # Card | Bank Transfer | PayPal


@get("/assignments/mine", guards=[require_roles("freelancer", "client")])
async def my_assignments(request: UserRequest, conn: Conn) -> list[dict]:
    """Projects the freelancer is assigned to, or the client's assigned projects."""
    user = request.user
    column, value = ("v.freelancer_id", user.freelancer_id) if user.role == "freelancer" else ("v.client_id", user.client_id)
    return db.query(
        conn,
        f"""
        SELECT v.assignment_id, v.project_id, v.title, v.project_status, v.client_id, v.client_name,
               v.freelancer_id, v.freelancer_name, v.agreed_amount, v.platform_fee, v.amount_paid,
               v.outstanding_amount, v.payment_status, a.start_date, a.end_date
          FROM vw_project_payment_summary v
          JOIN Assignment a ON a.assignment_id = v.assignment_id
         WHERE {column} = ?
         ORDER BY a.start_date DESC
        """,
        (value,),
    )


@post("/assignments/{assignment_id:int}/payments", guards=[require_roles("client")])
async def record_payment(assignment_id: FromPath[int], data: JSONBody[PaymentBody], request: UserRequest, conn: Conn) -> dict:
    """The project's client records a payment to the freelancer."""
    owner = found(
        db.query_one(
            conn,
            "SELECT pr.client_id FROM Assignment a JOIN Project pr ON pr.project_id = a.project_id "
            "WHERE a.assignment_id = ?",
            (assignment_id,),
        ),
        "Assignment",
    )
    if owner["client_id"] != request.user.client_id:
        forbid("This project belongs to another client")

    payment_id = procedures.sp_record_payment(conn, assignment_id, data.amount, data.method)

    # Read back the totals the trigger recalculated.
    assignment = db.query_one(
        conn,
        "SELECT amount_paid, outstanding_amount, payment_status FROM vw_project_payment_summary WHERE assignment_id = ?",
        (assignment_id,),
    )
    return {"payment_id": payment_id, "assignment": assignment}


@get("/payments/mine", guards=[require_roles("freelancer", "client")])
async def my_payments(request: UserRequest, conn: Conn) -> list[dict]:
    """Payments client has made or the freelancer got"""
    user = request.user
    if user.role == "freelancer":
        rows = db.query(conn, PAYMENT_SELECT + " WHERE f.freelancer_id = ? ORDER BY pay.payment_date DESC", (user.freelancer_id,))
    else:
        rows = db.query(conn, PAYMENT_SELECT + " WHERE c.client_id = ? ORDER BY pay.payment_date DESC", (user.client_id,))

    for row in rows:
        row["other_party"] = row["client_name"] if user.role == "freelancer" else row["freelancer_name"]
        # What freelancer has once the platform fee is taken off
        row["net_amount"]  = round(row["amount"] * (1 - config.PLATFORM_FEE_RATE), 2)
    return rows


@get("/admin/payments", guards=[require_roles("admin", "manager")])
async def all_payments(conn: Conn) -> list[dict]:
    """Every payment on the platform (view only)."""
    return db.query(conn, PAYMENT_SELECT + " ORDER BY pay.payment_date DESC")


handlers = [my_assignments, record_payment, my_payments, all_payments]
