"""browsing, posting, completing, cancelling and matching of projects"""

from dataclasses import dataclass, field

from litestar import get, post
from litestar.params import FromPath, FromQuery, JSONBody

from app import db, procedures
from app.routes.common import Conn, UserRequest, forbid, found
from app.security import CurrentUser, require_roles

PROJECT_SELECT = """
    SELECT p.project_id, p.title, p.description, p.budget, p.posted_date, p.deadline,
           p.status, p.completed_date,
           p.client_id, COALESCE(c.organisation_name, c.contact_name) AS client_name,
           p.service_id, s.service_name, s.category_id, sc.category_name,
           (SELECT COUNT(*) FROM Proposal pr WHERE pr.project_id = p.project_id) AS proposal_count
      FROM Project p
      JOIN Client c         ON c.client_id = p.client_id
      JOIN AIService s      ON s.service_id = p.service_id
      JOIN SkillCategory sc ON sc.category_id = s.category_id
"""


# The parts of an assignment anyone logged in can see.
PUBLIC_ASSIGNMENT_FIELDS = ("assignment_id", "freelancer_id", "freelancer_name", "start_date", "end_date")


@dataclass
class ProjectBody:
    title: str
    description: str
    service_id: int
    budget: float
    deadline: str                       # 'YYYY-MM-DD'
    skill_ids: list[int] = field(default_factory=list)


def find_projects(conn, where: list[str], params: list, limit: int = 50, offset: int = 0) -> dict:
    """Exec the project list query with filters"""
    where_sql = (" WHERE " + " AND ".join(where)) if where else ""
    total = db.query_one(
        conn,
        "SELECT COUNT(*) AS n FROM Project p JOIN AIService s ON s.service_id = p.service_id" + where_sql,
        params,
    )["n"]
    items = db.query(
        conn,
        db.paginate(PROJECT_SELECT + where_sql + " ORDER BY p.posted_date DESC, p.project_id DESC", limit, offset),
        params,
    )
    _attach_skills(conn, items)
    return {"items": items, "total": total}


def _attach_skills(conn, projects: list[dict]) -> None:
    """Add a skills list to each project using one query"""
    if not projects:
        return
    placeholders = ", ".join("?" for _ in projects)
    rows = db.query(
        conn,
        f"""
        SELECT ps.project_id, s.skill_id, s.skill_name
          FROM ProjectSkill ps
          JOIN AISkill s ON s.skill_id = ps.skill_id
         WHERE ps.project_id IN ({placeholders})
         ORDER BY s.skill_name
        """,
        [project["project_id"] for project in projects],
    )
    by_project: dict[int, list[dict]] = {}
    for row in rows:
        by_project.setdefault(row["project_id"], []).append({"skill_id": row["skill_id"], "skill_name": row["skill_name"]})
    for project in projects:
        project["skills"] = by_project.get(project["project_id"], [])


def get_project_or_404(conn, project_id: int) -> dict:
    return found(db.query_one(conn, "SELECT * FROM Project WHERE project_id = ?", (project_id,)), "Project")


def assigned_freelancer_id(conn, project_id: int) -> int | None:
    row = db.query_one(
        conn,
        "SELECT p.freelancer_id FROM Assignment a JOIN Proposal p ON p.proposal_id = a.proposal_id "
        "WHERE a.project_id = ?",
        (project_id,),
    )
    return row["freelancer_id"] if row else None


def require_owner_or_admin(project: dict, user: CurrentUser) -> None:
    """Only the client who posted the project or an admin can continue."""
    if user.role == "admin":
        return
    if user.role != "client" or project["client_id"] != user.client_id:
        forbid("This project belongs to another client")


def is_party(conn, project: dict, user: CurrentUser) -> bool:
    """True for the a client and assigned freelancer"""
    if user.role == "client":
        return project["client_id"] == user.client_id
    if user.role == "freelancer":
        return assigned_freelancer_id(conn, project["project_id"]) == user.freelancer_id
    return False


# --- browsing ----------------------------------------------------------------

@get("/projects")
async def list_projects(request: UserRequest, conn: Conn, status: FromQuery[str | None] = None,
                        category_id: FromQuery[int | None] = None, skill_id: FromQuery[int | None] = None,
                        q: FromQuery[str | None] = None, mine: FromQuery[int | None] = None,
                        limit: FromQuery[int] = 50, offset: FromQuery[int] = 0) -> dict:
    where: list[str] = []
    params: list = []
    if status:
        where.append("p.status = ?")
        params.append(status)
    if category_id is not None:
        where.append("s.category_id = ?")
        params.append(category_id)
    if skill_id is not None:
        where.append("EXISTS (SELECT 1 FROM ProjectSkill ps WHERE ps.project_id = p.project_id AND ps.skill_id = ?)")
        params.append(skill_id)
    if q and q.strip():
        where.append("(LOWER(p.title) LIKE ? OR LOWER(p.description) LIKE ?)")
        pattern = f"%{q.strip().lower()}%"
        params += [pattern, pattern]
    if mine and request.user.role == "client":
        where.append("p.client_id = ?")
        params.append(request.user.client_id)

    limit = max(1, min(limit, 100))
    return find_projects(conn, where, params, limit, max(0, offset))


@get("/projects/{project_id:int}")
async def get_project(project_id: FromPath[int], request: UserRequest, conn: Conn) -> dict:
    user = request.user
    project = found(db.query_one(conn, PROJECT_SELECT + " WHERE p.project_id = ?", (project_id,)), "Project")
    _attach_skills(conn, [project])

    project["client"] = db.query_one(
        conn,
        "SELECT client_id, COALESCE(organisation_name, contact_name) AS client_name, client_type, country "
        "FROM Client WHERE client_id = ?",
        (project["client_id"],),
    )
    # The payment view gives agreed / paid / outstanding amounts in one row.
    project["assignment"] = db.query_one(
        conn,
        """
        SELECT v.assignment_id, v.freelancer_id, v.freelancer_name, v.agreed_amount, v.platform_fee,
               v.amount_paid, v.outstanding_amount, v.payment_status, a.start_date, a.end_date
          FROM vw_project_payment_summary v
          JOIN Assignment a ON a.assignment_id = v.assignment_id
         WHERE v.project_id = ?
        """,
        (project_id,),
    )
    project["reviews"] = db.query(
        conn,
        "SELECT review_id, direction, rating, comment, created_at FROM Review WHERE project_id = ? ORDER BY created_at",
        (project_id,),
    )

    project["my_proposal"] = None
    if user.role == "freelancer":
        project["my_proposal"] = db.query_one(
            conn,
            "SELECT proposal_id, bid_amount, estimated_days, cover_letter, status, submitted_at "
            "FROM Proposal WHERE project_id = ? AND freelancer_id = ?",
            (project_id, user.freelancer_id),
        )

    assignment = project["assignment"]
    project["viewer"] = {
        "is_owner": user.role == "client" and project["client_id"] == user.client_id,
        "is_assigned_freelancer": (
            user.role == "freelancer" and assignment is not None and assignment["freelancer_id"] == user.freelancer_id
        ),
    }

    # private to two parties and staff. others see who is working on only
    may_see_money = (
        project["viewer"]["is_owner"]
        or project["viewer"]["is_assigned_freelancer"]
        or user.role in ("admin", "manager")
    )
    if assignment is not None and not may_see_money:
        project["assignment"] = {key: assignment[key] for key in PUBLIC_ASSIGNMENT_FIELDS}
    return project


# posting and managing

@post("/projects", guards=[require_roles("client")])
async def create_project(data: JSONBody[ProjectBody], request: UserRequest, conn: Conn) -> dict:
    project_id = procedures.sp_register_project(
        conn, request.user.client_id, data.title, data.description, data.service_id,
        data.budget, data.deadline, data.skill_ids,
    )
    return {"project_id": project_id}


@post("/projects/{project_id:int}/complete", guards=[require_roles("client", "admin")], status_code=200)
async def complete_project(project_id: FromPath[int], request: UserRequest, conn: Conn) -> dict:
    procedures.sp_complete_project(conn, project_id, request.user.role, request.user.client_id)
    return {"project_id": project_id, "status": "Completed"}


@post("/projects/{project_id:int}/cancel", guards=[require_roles("client", "admin")], status_code=200)
async def cancel_project(project_id: FromPath[int], request: UserRequest, conn: Conn) -> dict:
    procedures.sp_cancel_project(conn, project_id, request.user.role, request.user.client_id)
    return {"project_id": project_id, "status": "Cancelled"}


@get("/projects/{project_id:int}/matches")
async def project_matches(project_id: FromPath[int], request: UserRequest, conn: Conn) -> list[dict]:
    """Freelancers who has skills that fit the project"""
    project = get_project_or_404(conn, project_id)
    require_owner_or_admin(project, request.user)

    matches = procedures.sp_find_freelancers_by_skills(conn, project_id)
    proposed = {
        row["freelancer_id"]
        for row in db.query(conn, "SELECT freelancer_id FROM Proposal WHERE project_id = ?", (project_id,))
    }
    for match in matches:
        match["has_proposed"] = match["freelancer_id"] in proposed
    return matches


handlers = [list_projects, get_project, create_project, complete_project, cancel_project, project_matches]
