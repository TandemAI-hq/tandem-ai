"""AI categories, skills and services.

Eevryone can read; Only administrators can manupilate.
"""

from dataclasses import dataclass

from litestar import delete, get, post, put
from litestar.params import FromPath, FromQuery, JSONBody

from app import db
from app.db import DbRuleError
from app.routes.common import Conn, found
from app.security import require_roles

SKILL_SELECT = """
    SELECT s.skill_id, s.skill_name, s.description, s.category_id, sc.category_name
      FROM AISkill s
      JOIN SkillCategory sc ON sc.category_id = s.category_id
"""

SERVICE_SELECT = """
    SELECT s.service_id, s.service_name, s.description, s.base_price, s.category_id, sc.category_name
      FROM AIService s
      JOIN SkillCategory sc ON sc.category_id = s.category_id
"""

CATEGORY_SELECT = """
    SELECT sc.category_id, sc.category_name, sc.description,
           (SELECT COUNT(*) FROM AISkill s   WHERE s.category_id = sc.category_id) AS skill_count,
           (SELECT COUNT(*) FROM AIService s WHERE s.category_id = sc.category_id) AS service_count
      FROM SkillCategory sc
"""


# categories

@get("/categories", exclude_from_auth=True)
async def list_categories(conn: Conn) -> list[dict]:
    return db.query(conn, CATEGORY_SELECT + " ORDER BY sc.category_name")


# skills

@get("/skills", exclude_from_auth=True)
async def list_skills(conn: Conn, category_id: FromQuery[int | None] = None) -> list[dict]:
    if category_id is None:
        return db.query(conn, SKILL_SELECT + " ORDER BY sc.category_name, s.skill_name")
    return db.query(conn, SKILL_SELECT + " WHERE s.category_id = ? ORDER BY s.skill_name", (category_id,))


# services

@get("/services", exclude_from_auth=True)
async def list_services(conn: Conn, category_id: FromQuery[int | None] = None) -> list[dict]:
    if category_id is None:
        return db.query(conn, SERVICE_SELECT + " ORDER BY sc.category_name, s.service_name")
    return db.query(conn, SERVICE_SELECT + " WHERE s.category_id = ? ORDER BY s.service_name", (category_id,))


handlers = [list_categories, list_skills, list_services]
