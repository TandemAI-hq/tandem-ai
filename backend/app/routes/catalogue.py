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

ADMIN_ONLY = [require_roles("admin")]


@dataclass
class CategoryBody:
    category_name: str
    description: str = ""


@dataclass
class SkillBody:
    category_id: int
    skill_name: str
    description: str = ""


@dataclass
class ServiceBody:
    category_id: int
    service_name: str
    base_price: float
    description: str = ""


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


def _name(value: str, what: str) -> str:
    value = (value or "").strip()
    if not value:
        raise DbRuleError(f"Enter a name for the {what}")
    return value


def _delete(conn, table: str, key: str, row_id: int, what: str) -> dict:
    """Delete one catalogue row, explaining clearly when something still uses it."""
    found(db.query_one(conn, f"SELECT {key} FROM {table} WHERE {key} = ?", (row_id,)), what.capitalize())
    try:
        with db.transaction(conn):
            db.execute(conn, f"DELETE FROM {table} WHERE {key} = ?", (row_id,))
    except DbRuleError:
        # The foreign keys stop us deleting something that other rows point to.
        raise DbRuleError(f"This {what} is in use and cannot be deleted") from None
    return {"detail": f"{what.capitalize()} deleted"}


# categories

@get("/categories", exclude_from_auth=True)
async def list_categories(conn: Conn) -> list[dict]:
    return db.query(conn, CATEGORY_SELECT + " ORDER BY sc.category_name")


@post("/categories", guards=ADMIN_ONLY)
async def create_category(data: JSONBody[CategoryBody], conn: Conn) -> dict:
    with db.transaction(conn):
        category_id = db.execute(
            conn,
            "INSERT INTO SkillCategory (category_name, description) VALUES (?, ?)",
            (_name(data.category_name, "category"), data.description.strip()),
        )
    return db.query_one(conn, CATEGORY_SELECT + " WHERE sc.category_id = ?", (category_id,))


@put("/categories/{category_id:int}", guards=ADMIN_ONLY)
async def update_category(category_id: FromPath[int], data: JSONBody[CategoryBody], conn: Conn) -> dict:
    found(db.query_one(conn, "SELECT category_id FROM SkillCategory WHERE category_id = ?", (category_id,)), "Category")
    with db.transaction(conn):
        db.execute(
            conn,
            "UPDATE SkillCategory SET category_name = ?, description = ? WHERE category_id = ?",
            (_name(data.category_name, "category"), data.description.strip(), category_id),
        )
    return db.query_one(conn, CATEGORY_SELECT + " WHERE sc.category_id = ?", (category_id,))


@delete("/categories/{category_id:int}", guards=ADMIN_ONLY, status_code=200)
async def delete_category(category_id: FromPath[int], conn: Conn) -> dict:
    return _delete(conn, "SkillCategory", "category_id", category_id, "category")


# skills

@get("/skills", exclude_from_auth=True)
async def list_skills(conn: Conn, category_id: FromQuery[int | None] = None) -> list[dict]:
    if category_id is None:
        return db.query(conn, SKILL_SELECT + " ORDER BY sc.category_name, s.skill_name")
    return db.query(conn, SKILL_SELECT + " WHERE s.category_id = ? ORDER BY s.skill_name", (category_id,))


@post("/skills", guards=ADMIN_ONLY)
async def create_skill(data: JSONBody[SkillBody], conn: Conn) -> dict:
    with db.transaction(conn):
        skill_id = db.execute(
            conn,
            "INSERT INTO AISkill (category_id, skill_name, description) VALUES (?, ?, ?)",
            (data.category_id, _name(data.skill_name, "skill"), data.description.strip()),
        )
    return db.query_one(conn, SKILL_SELECT + " WHERE s.skill_id = ?", (skill_id,))


@put("/skills/{skill_id:int}", guards=ADMIN_ONLY)
async def update_skill(skill_id: FromPath[int], data: JSONBody[SkillBody], conn: Conn) -> dict:
    found(db.query_one(conn, "SELECT skill_id FROM AISkill WHERE skill_id = ?", (skill_id,)), "Skill")
    with db.transaction(conn):
        db.execute(
            conn,
            "UPDATE AISkill SET category_id = ?, skill_name = ?, description = ? WHERE skill_id = ?",
            (data.category_id, _name(data.skill_name, "skill"), data.description.strip(), skill_id),
        )
    return db.query_one(conn, SKILL_SELECT + " WHERE s.skill_id = ?", (skill_id,))


@delete("/skills/{skill_id:int}", guards=ADMIN_ONLY, status_code=200)
async def delete_skill(skill_id: FromPath[int], conn: Conn) -> dict:
    return _delete(conn, "AISkill", "skill_id", skill_id, "skill")


# services

@get("/services", exclude_from_auth=True)
async def list_services(conn: Conn, category_id: FromQuery[int | None] = None) -> list[dict]:
    if category_id is None:
        return db.query(conn, SERVICE_SELECT + " ORDER BY sc.category_name, s.service_name")
    return db.query(conn, SERVICE_SELECT + " WHERE s.category_id = ? ORDER BY s.service_name", (category_id,))


@post("/services", guards=ADMIN_ONLY)
async def create_service(data: JSONBody[ServiceBody], conn: Conn) -> dict:
    with db.transaction(conn):
        service_id = db.execute(
            conn,
            "INSERT INTO AIService (category_id, service_name, description, base_price) VALUES (?, ?, ?, ?)",
            (data.category_id, _name(data.service_name, "service"), data.description.strip(), data.base_price),
        )
    return db.query_one(conn, SERVICE_SELECT + " WHERE s.service_id = ?", (service_id,))


@put("/services/{service_id:int}", guards=ADMIN_ONLY)
async def update_service(service_id: FromPath[int], data: JSONBody[ServiceBody], conn: Conn) -> dict:
    found(db.query_one(conn, "SELECT service_id FROM AIService WHERE service_id = ?", (service_id,)), "Service")
    with db.transaction(conn):
        db.execute(
            conn,
            "UPDATE AIService SET category_id = ?, service_name = ?, description = ?, base_price = ? WHERE service_id = ?",
            (data.category_id, _name(data.service_name, "service"), data.description.strip(), data.base_price, service_id),
        )
    return db.query_one(conn, SERVICE_SELECT + " WHERE s.service_id = ?", (service_id,))


@delete("/services/{service_id:int}", guards=ADMIN_ONLY, status_code=200)
async def delete_service(service_id: FromPath[int], conn: Conn) -> dict:
    return _delete(conn, "AIService", "service_id", service_id, "service")


handlers = [
    list_categories, create_category, update_category, delete_category,
    list_skills, create_skill, update_skill, delete_skill,
    list_services, create_service, update_service, delete_service,
]
