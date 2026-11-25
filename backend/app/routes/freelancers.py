"""Freelancer profilesm skills and services."""

from dataclasses import dataclass

from litestar import get, put
from litestar.params import FromPath, FromQuery, JSONBody

from app import db, procedures
from app.db import DbRuleError
from app.routes.common import Conn, UserRequest, found
from app.security import require_roles

FREELANCER_ONLY = [require_roles("freelancer")]
PROFICIENCY_LEVELS = ("Beginner", "Intermediate", "Expert")


@dataclass
class FreelancerProfileBody:
    full_name: str
    headline: str = ""
    bio: str = ""
    hourly_rate: float = 0
    country: str = ""
    experience_years: int = 0


@dataclass
class SkillItem:
    skill_id: int
    proficiency: str = "Intermediate"


@dataclass
class ServiceItem:
    service_id: int
    price: float


def freelancer_skills(conn, freelancer_id: int) -> list[dict]:
    return db.query(
        conn,
        """
        SELECT s.skill_id, s.skill_name, sc.category_name, fs.proficiency
          FROM FreelancerSkill fs
          JOIN AISkill s        ON s.skill_id = fs.skill_id
          JOIN SkillCategory sc ON sc.category_id = s.category_id
         WHERE fs.freelancer_id = ?
         ORDER BY sc.category_name, s.skill_name
        """,
        (freelancer_id,),
    )


def freelancer_services(conn, freelancer_id: int) -> list[dict]:
    return db.query(
        conn,
        """
        SELECT s.service_id, s.service_name, s.base_price, fs.price
          FROM FreelancerService fs
          JOIN AIService s ON s.service_id = fs.service_id
         WHERE fs.freelancer_id = ?
         ORDER BY s.service_name
        """,
        (freelancer_id,),
    )


def freelancer_reviews(conn, freelancer_id: int) -> list[dict]:
    """Reviews by clients"""
    return db.query(
        conn,
        """
        SELECT r.review_id, r.project_id, pr.title AS project_title, r.rating, r.comment, r.created_at,
               COALESCE(c.organisation_name, c.contact_name) AS reviewer_name
          FROM Review r
          JOIN Project pr   ON pr.project_id = r.project_id
          JOIN Client c     ON c.client_id = pr.client_id
          JOIN Assignment a ON a.project_id = r.project_id
          JOIN Proposal p   ON p.proposal_id = a.proposal_id
         WHERE p.freelancer_id = ?
           AND r.direction = 'ClientToFreelancer'
         ORDER BY r.created_at DESC
        """,
        (freelancer_id,),
    )


@get("/freelancers")
async def list_freelancers(conn: Conn, skill_id: FromQuery[int | None] = None, category_id: FromQuery[int | None] = None,
                           q: FromQuery[str | None] = None) -> list[dict]:
    """Active freelancers; Optional filters for narrowing"""
    where = ["ua.is_active = 1"]
    params: list = []
    if skill_id is not None:
        where.append(
            "EXISTS (SELECT 1 FROM FreelancerSkill fs WHERE fs.freelancer_id = f.freelancer_id AND fs.skill_id = ?)"
        )
        params.append(skill_id)
    if category_id is not None:
        where.append(
            "EXISTS (SELECT 1 FROM FreelancerSkill fs JOIN AISkill s ON s.skill_id = fs.skill_id "
            "WHERE fs.freelancer_id = f.freelancer_id AND s.category_id = ?)"
        )
        params.append(category_id)
    if q and q.strip():
        where.append("(LOWER(f.full_name) LIKE ? OR LOWER(f.headline) LIKE ?)")
        pattern = f"%{q.strip().lower()}%"
        params += [pattern, pattern]

    freelancers = db.query(
        conn,
        f"""
        SELECT f.freelancer_id, f.full_name, f.headline, f.country, f.hourly_rate, f.experience_years,
               v.avg_rating, v.projects_completed
          FROM Freelancer f
          JOIN UserAccount ua                  ON ua.account_id = f.account_id
          JOIN vw_freelancer_project_summary v ON v.freelancer_id = f.freelancer_id
         WHERE {" AND ".join(where)}
         ORDER BY v.avg_rating DESC, f.full_name
        """,
        params,
    )

    # One extra query fetches every freelancer's skill names.
    skill_rows = db.query(
        conn,
        "SELECT fs.freelancer_id, s.skill_name FROM FreelancerSkill fs "
        "JOIN AISkill s ON s.skill_id = fs.skill_id ORDER BY s.skill_name",
    )
    skills_by_freelancer: dict[int, list[str]] = {}
    for row in skill_rows:
        skills_by_freelancer.setdefault(row["freelancer_id"], []).append(row["skill_name"])
    for freelancer in freelancers:
        freelancer["skills"] = skills_by_freelancer.get(freelancer["freelancer_id"], [])
    return freelancers


@get("/freelancers/{freelancer_id:int}")
async def get_freelancer(freelancer_id: FromPath[int], conn: Conn) -> dict:
    return _freelancer_detail(conn, freelancer_id)


def _freelancer_detail(conn, freelancer_id: int) -> dict:
    freelancer = found(
        db.query_one(
            conn,
            """
            SELECT f.freelancer_id, f.full_name, f.headline, f.bio, f.hourly_rate, f.country,
                   f.experience_years, ua.created_at AS member_since
              FROM Freelancer f
              JOIN UserAccount ua ON ua.account_id = f.account_id
             WHERE f.freelancer_id = ?
            """,
            (freelancer_id,),
        ),
        "Freelancer",
    )
    freelancer["avg_rating"] = procedures.fn_freelancer_avg_rating(conn, freelancer_id)
    freelancer["total_earnings"] = procedures.fn_freelancer_total_earnings(conn, freelancer_id)
    freelancer["summary"] = db.query_one(
        conn, "SELECT * FROM vw_freelancer_project_summary WHERE freelancer_id = ?", (freelancer_id,)
    )
    freelancer["skills"] = freelancer_skills(conn, freelancer_id)
    freelancer["services"] = freelancer_services(conn, freelancer_id)
    freelancer["reviews"] = freelancer_reviews(conn, freelancer_id)
    return freelancer


@put("/freelancers/me", guards=FREELANCER_ONLY)
async def update_my_profile(data: JSONBody[FreelancerProfileBody], request: UserRequest, conn: Conn) -> dict:
    if not data.full_name.strip():
        raise DbRuleError("Enter your name")
    freelancer_id = request.user.freelancer_id
    with db.transaction(conn):
        db.execute(
            conn,
            "UPDATE Freelancer SET full_name = ?, headline = ?, bio = ?, hourly_rate = ?, country = ?, "
            "experience_years = ? WHERE freelancer_id = ?",
            (data.full_name.strip(), data.headline.strip(), data.bio.strip(), data.hourly_rate,
             data.country.strip(), data.experience_years, freelancer_id),
        )
    return _freelancer_detail(conn, freelancer_id)


@put("/freelancers/me/skills", guards=FREELANCER_ONLY)
async def replace_my_skills(data: JSONBody[list[SkillItem]], request: UserRequest, conn: Conn) -> list[dict]:
    """Replace the freelancer's whole skill list with the one sent."""
    freelancer_id = request.user.freelancer_id
    for item in data:
        if item.proficiency not in PROFICIENCY_LEVELS:
            raise DbRuleError("Proficiency must be one of: " + ", ".join(PROFICIENCY_LEVELS))

    # Delete-then-insert inside one transaction: if any insert fails the old one is kept.
    with db.transaction(conn):
        db.execute(conn, "DELETE FROM FreelancerSkill WHERE freelancer_id = ?", (freelancer_id,))
        for skill_id, proficiency in {item.skill_id: item.proficiency for item in data}.items():
            db.execute(
                conn,
                "INSERT INTO FreelancerSkill (freelancer_id, skill_id, proficiency) VALUES (?, ?, ?)",
                (freelancer_id, skill_id, proficiency),
            )
    return freelancer_skills(conn, freelancer_id)


@put("/freelancers/me/services", guards=FREELANCER_ONLY)
async def replace_my_services(data: JSONBody[list[ServiceItem]], request: UserRequest, conn: Conn) -> list[dict]:
    """Replace the freelancer's whole service list with the one sent."""
    freelancer_id = request.user.freelancer_id
    with db.transaction(conn):
        db.execute(conn, "DELETE FROM FreelancerService WHERE freelancer_id = ?", (freelancer_id,))
        for service_id, price in {item.service_id: item.price for item in data}.items():
            db.execute(
                conn,
                "INSERT INTO FreelancerService (freelancer_id, service_id, price) VALUES (?, ?, ?)",
                (freelancer_id, service_id, price),
            )
    return freelancer_services(conn, freelancer_id)


handlers = [list_freelancers, get_freelancer, update_my_profile, replace_my_skills, replace_my_services]
