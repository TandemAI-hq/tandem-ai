"""Client profiles"""

from dataclasses import dataclass

from litestar import get, put
from litestar.params import FromPath, JSONBody

from app import db
from app.db import DbRuleError
from app.routes.common import Conn, UserRequest, found
from app.security import require_roles


@dataclass
class ClientProfileBody:
    contact_name: str
    organisation_name: str | None = None
    country: str = ""


def client_reviews(conn, client_id: int) -> list[dict]:
    """Reviews freelancers have written about a client."""
    return db.query(
        conn,
        """
        SELECT r.review_id, r.project_id, pr.title AS project_title, r.rating, r.comment, r.created_at,
               f.full_name AS reviewer_name
          FROM Review r
          JOIN Project pr   ON pr.project_id = r.project_id
          JOIN Assignment a ON a.project_id = r.project_id
          JOIN Proposal p   ON p.proposal_id = a.proposal_id
          JOIN Freelancer f ON f.freelancer_id = p.freelancer_id
         WHERE pr.client_id = ?
           AND r.direction = 'FreelancerToClient'
         ORDER BY r.created_at DESC
        """,
        (client_id,),
    )


def _client_detail(conn, client_id: int) -> dict:
    client = found(
        db.query_one(
            conn,
            """
            SELECT c.client_id, COALESCE(c.organisation_name, c.contact_name) AS client_name,
                   c.contact_name, c.organisation_name, c.client_type, c.country,
                   ua.created_at AS member_since
              FROM Client c
              JOIN UserAccount ua ON ua.account_id = c.account_id
             WHERE c.client_id = ?
            """,
            (client_id,),
        ),
        "Client",
    )
    client["summary"] = db.query_one(conn, "SELECT * FROM vw_client_project_summary WHERE client_id = ?", (client_id,))
    client["reviews"] = client_reviews(conn, client_id)
    ratings = [review["rating"] for review in client["reviews"]]
    client["avg_rating"] = round(sum(ratings) / len(ratings), 2) if ratings else 0.0
    return client


@get("/clients/{client_id:int}")
async def get_client(client_id: FromPath[int], conn: Conn) -> dict:
    return _client_detail(conn, client_id)


@put("/clients/me", guards=[require_roles("client")])
async def update_my_profile(data: JSONBody[ClientProfileBody], request: UserRequest, conn: Conn) -> dict:
    if not data.contact_name.strip():
        raise DbRuleError("Enter a contact name")
    organisation = (data.organisation_name or "").strip() or None
    client_id = request.user.client_id
    with db.transaction(conn):
        db.execute(
            conn,
            "UPDATE Client SET contact_name = ?, organisation_name = ?, client_type = ?, country = ? "
            "WHERE client_id = ?",
            (data.contact_name.strip(), organisation, "Organisation" if organisation else "Individual",
             data.country.strip(), client_id),
        )
    return _client_detail(conn, client_id)


handlers = [get_client, update_my_profile]
