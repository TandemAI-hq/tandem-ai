"""Ratings and reviews"""

from dataclasses import dataclass

from litestar import get, post
from litestar.params import FromPath, JSONBody

from app import db
from app.db import DbRuleError
from app.routes.clients import client_reviews
from app.routes.common import Conn, UserRequest, forbid
from app.routes.freelancers import freelancer_reviews
from app.routes.projects import get_project_or_404, is_party


@dataclass
class ReviewBody:
    rating: int
    comment: str = ""


@post("/projects/{project_id:int}/reviews")
async def create_review(project_id: FromPath[int], data: JSONBody[ReviewBody], request: UserRequest, conn: Conn) -> dict:
    """The client reviews the freelancer or vise versa
    The database also checks:
      - the project must be Completed
      - one review per side
      - rating between 1 and 5
    """
    project = get_project_or_404(conn, project_id)
    if not is_party(conn, project, request.user):
        forbid("Only the client and the assigned freelancer can review this project")
    if not 1 <= data.rating <= 5:
        raise DbRuleError("The rating must be between 1 and 5")

    direction = "ClientToFreelancer" if request.user.role == "client" else "FreelancerToClient"
    with db.transaction(conn):
        review_id = db.execute(
            conn,
            "INSERT INTO Review (project_id, direction, rating, comment) VALUES (?, ?, ?, ?)",
            (project_id, direction, data.rating, data.comment.strip()),
        )
    return {"review_id": review_id, "direction": direction}


@get("/freelancers/{freelancer_id:int}/reviews")
async def reviews_of_freelancer(freelancer_id: FromPath[int], conn: Conn) -> list[dict]:
    return freelancer_reviews(conn, freelancer_id)


@get("/clients/{client_id:int}/reviews")
async def reviews_of_client(client_id: FromPath[int], conn: Conn) -> list[dict]:
    return client_reviews(conn, client_id)


handlers = [create_review, reviews_of_freelancer, reviews_of_client]
