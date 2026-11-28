"""Optional AI-assisted features.

These routes only work when ANTHROPIC_API_KEY is set. Without it they answer
503 and the web app hides the buttons that call them.

UNTESTED beyond the "no key" behaviour: see app/ai_client.py.
"""

from dataclasses import dataclass

from litestar import get, post
from litestar.exceptions import HTTPException
from litestar.params import JSONBody

from app import ai_client, db
from app.db import DbRuleError
from app.routes.common import Conn, UserRequest, found
from app.routes.projects import get_project_or_404, require_owner_or_admin
from app.security import require_roles


@dataclass
class DraftBody:
    idea: str


def _require_ai() -> None:
    if not ai_client.is_enabled():
        raise HTTPException(status_code=503, detail="AI features are not configured")


async def _call(coroutine):
    """Executes an AI call, turning its errors into a reply with a message"""
    try:
        return await coroutine
    except ai_client.AiError as error:
        raise HTTPException(status_code=502, detail=str(error)) from None


@get("/ai/status")
async def ai_status() -> dict:
    """Lets the web app decide whether to show the AI buttons."""
    return {"enabled": ai_client.is_enabled()}


@post("/ai/draft-project", guards=[require_roles("client")], status_code=200)
async def draft_project(data: JSONBody[DraftBody], conn: Conn) -> dict:
    _require_ai()
    idea = data.idea.strip()
    if not idea:
        raise DbRuleError("Describe your idea in a sentence or two first")
    if len(idea) > 2000:
        raise DbRuleError("Please keep the idea under 2000 characters")

    skill_names = [row["skill_name"] for row in db.query(conn, "SELECT skill_name FROM AISkill ORDER BY skill_name")]
    return await _call(ai_client.draft_project(idea, skill_names))


handlers = [ai_status, draft_project]
