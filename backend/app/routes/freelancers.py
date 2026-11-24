"""Freelancer profilesm skills and services."""

from dataclasses import dataclass

from litestar import get, put
from litestar.params import FromPath, FromQuery, JSONBody

from app import db, procedures
from app.db import DbRuleError
from app.routes.common import Conn, UserRequest, found
from app.security import require_roles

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


handlers = [list_freelancers, get_freelancer]
