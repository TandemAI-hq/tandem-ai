"""
Optional AI feats using the Claude API. They are switched on by setting ANTHROPIC_API_KEY;
if disabled the other parts of the  app works the same
"""

import json

import anthropic

from app import config

MODEL = "claude-opus-5-5"

# let the API retry it on fallback model
FALLBACK_BETAS = ["server-side-fallback-2026-07-01"]
FALLBACKS = "default"


class AiError(Exception):
    """The AI service could not give an answer"""


def is_enabled() -> bool:
    return bool(config.ANTHROPIC_API_KEY)


def _client() -> anthropic.AsyncAnthropic:
    return anthropic.AsyncAnthropic(api_key=config.ANTHROPIC_API_KEY)


async def _ask(system: str, prompt: str, json_schema: dict | None = None) -> str:
    """Send one request and return the text of the reply; the reply is guaranteed to be JSON that
    matches"""
    output_config: dict = {"effort": "low"}
    if json_schema is not None:
        output_config["format"] = {"type": "json_schema", "schema": json_schema}

    try:
        response = await _client().beta.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=system,
            messages=[{"role": "user", "content": prompt}],
            output_config=output_config,
            betas=FALLBACK_BETAS,
            fallbacks=FALLBACKS,
        )
    except anthropic.AuthenticationError:
        raise AiError("The AI service rejected the API key. Check ANTHROPIC_API_KEY") from None
    except anthropic.RateLimitError:
        raise AiError("The AI service is busy. Please try again in a minute") from None
    except anthropic.APIStatusError as error:
        raise AiError(f"The AI service returned an error ({error.status_code})") from None
    except anthropic.APIConnectionError:
        raise AiError("Could not reach the AI service. Check the internet connection") from None

    if response.stop_reason == "refusal":
        raise AiError("The AI service declined this request")
    if response.stop_reason == "max_tokens":
        raise AiError("The AI answer was cut off. Please try a shorter request")

    text = "".join(block.text for block in response.content if block.type == "text").strip()
    if not text:
        raise AiError("The AI service returned an empty answer")
    return text


# turn a client's rough idea into a project proposal

DRAFT_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "description": {"type": "string"},
        "suggested_skills": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["title", "description", "suggested_skills"],
    "additionalProperties": False,
}

DRAFT_SYSTEM = (
    "You help clients on a freelancing marketplace for AI work write clear project postings. "
    "The posting will be read by freelance AI engineers deciding whether to bid, so it should say "
    "what the client wants built, what data or material is available, and what a finished result "
    "looks like. Write in plain British English. Do not invent facts the client did not give; "
    "where something important is unknown, say it is to be agreed with the freelancer."
)


async def draft_project(idea: str, skill_names: list[str]) -> dict:
    """Returns  a sjon of {"title": str, "description": str, "suggested_siklls": [str]  }"""
    prompt = (
        "Here is the client's rough idea, between the tags:\n"
        f"<idea>\n{idea}\n</idea>\n\n"
        "Write a short title (under 80 characters) and a description of 80 to 150 words.\n\n"
        "Then choose the skills a freelancer would need. Choose only from this list, copying the "
        "names exactly, and pick at most four:\n"
        + "\n".join(f"- {name}" for name in skill_names)
    )
    text = await _ask(DRAFT_SYSTEM, prompt, DRAFT_SCHEMA)
    try:
        draft = json.loads(text)
    except json.JSONDecodeError:
        raise AiError("The AI answer could not be read. Please try again") from None

    # Keep only suggestions that really are skills
    known = set(skill_names)
    draft["suggested_skills"] = [name for name in draft.get("suggested_skills", []) if name in known]
    return draft


# explain why a freelancer suits a project

EXPLAIN_SYSTEM = (
    "You help clients on a freelancing marketplace for AI work compare freelancers. "
    "You are given a project and one freelancer's profile. Explain to the client, in three or "
    "four plain sentences, how well this freelancer fits the project: which required skills they "
    "have, which they lack, and anything in their track record that matters. Be balanced and "
    "specific, use only the facts given, and do not tell the client whom to hire."
)


async def explain_match(project: dict, freelancer: dict) -> str:
    prompt = (
        "<project>\n" + json.dumps(project, indent=2, default=str) + "\n</project>\n\n"
        "<freelancer>\n" + json.dumps(freelancer, indent=2, default=str) + "\n</freelancer>"
    )
    return await _ask(EXPLAIN_SYSTEM, prompt)
