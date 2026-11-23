"""submitting, listing, accepting and withdrawing of proposas"""

from dataclasses import dataclass

from litestar import get, post
from litestar.params import FromPath, JSONBody

from app import db, procedures
from app.routes.common import Conn, UserRequest
from app.routes.projects import get_project_or_404, require_owner_or_admin
from app.security import require_roles


@dataclass
class ProposalBody:
    bid_amount: float
    estimated_days: int
    cover_letter: str = ""


@post("/projects/{project_id:int}/proposals", guards=[require_roles("freelancer")])
async def submit_proposal(project_id: FromPath[int], data: JSONBody[ProposalBody], request: UserRequest, conn: Conn) -> dict:
    proposal_id = procedures.sp_submit_proposal(
        conn, project_id, request.user.freelancer_id, data.bid_amount, data.estimated_days, data.cover_letter,
    )
    return {"proposal_id": proposal_id}


@get("/projects/{project_id:int}/proposals")
async def project_proposals(project_id: FromPath[int], request: UserRequest, conn: Conn) -> list[dict]:
    """All proposals for a project"""
    project = get_project_or_404(conn, project_id)
    require_owner_or_admin(project, request.user)
    return db.query(
        conn,
        """
        SELECT p.proposal_id, p.freelancer_id, f.full_name AS freelancer_name, f.headline,
               v.avg_rating, v.projects_completed,
               p.bid_amount, p.estimated_days, p.cover_letter, p.status, p.submitted_at
          FROM Proposal p
          JOIN Freelancer f                    ON f.freelancer_id = p.freelancer_id
          JOIN vw_freelancer_project_summary v ON v.freelancer_id = p.freelancer_id
         WHERE p.project_id = ?
         ORDER BY p.submitted_at
        """,
        (project_id,),
    )


@get("/proposals/mine", guards=[require_roles("freelancer")])
async def my_proposals(request: UserRequest, conn: Conn) -> list[dict]:
    return db.query(
        conn,
        """
        SELECT p.proposal_id, p.project_id, pr.title, pr.status AS project_status, pr.budget,
               COALESCE(c.organisation_name, c.contact_name) AS client_name,
               p.bid_amount, p.estimated_days, p.cover_letter, p.status, p.submitted_at
          FROM Proposal p
          JOIN Project pr ON pr.project_id = p.project_id
          JOIN Client c   ON c.client_id = pr.client_id
         WHERE p.freelancer_id = ?
         ORDER BY p.submitted_at DESC
        """,
        (request.user.freelancer_id,),
    )


@post("/proposals/{proposal_id:int}/accept", guards=[require_roles("client")], status_code=200)
async def accept_proposal(proposal_id: FromPath[int], request: UserRequest, conn: Conn) -> dict:
    assignment_id = procedures.sp_accept_proposal(conn, proposal_id, request.user.client_id)
    return {"assignment_id": assignment_id}


@post("/proposals/{proposal_id:int}/withdraw", guards=[require_roles("freelancer")], status_code=200)
async def withdraw_proposal(proposal_id: FromPath[int], request: UserRequest, conn: Conn) -> dict:
    procedures.sp_withdraw_proposal(conn, proposal_id, request.user.freelancer_id)
    return {"proposal_id": proposal_id, "status": "Withdrawn"}


handlers = [submit_proposal, project_proposals, my_proposals, accept_proposal, withdraw_proposal]
