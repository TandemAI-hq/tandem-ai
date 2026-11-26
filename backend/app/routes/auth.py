"""Register, log in, log out and 'who am I'"""

import re
from dataclasses import dataclass
from litestar import Response, get, post
from litestar.exceptions import NotAuthorizedException
from litestar.params import JSONBody

from app import db
from app.db import DbRuleError
from app.routes.common import Conn, UserRequest
from app.security import CurrentUser, hash_password, jwt_auth, load_user, verify_password

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass
class LoginBody:
    email: str
    password: str


@dataclass
class RegisterBody:
    role: str # "freelancer" or "client"
    email: str
    password: str
    full_name: str # the freelancer's name, or the client's contact name
    country: str = ""
    headline: str = "" # freelancers only
    organisation_name: str | None = None # clients only; leave empty for an individual


@post("/auth/login", status_code=200)
async def login(data: JSONBody[LoginBody], conn: Conn) -> Response[dict]:
    account = db.query_one(
        conn,
        "SELECT account_id, password_hash, is_active FROM UserAccount WHERE email = ?",
        (data.email.strip().lower(),),
    )
    if account is None or not verify_password(data.password, account["password_hash"]):
        raise NotAuthorizedException("Incorrect email or password")
    if not account["is_active"]:
        raise NotAuthorizedException("This account has been deactivated. Please contact an administrator")

    user = load_user(conn, account["account_id"])
    return _login_response(user, status_code=200)


@post("/auth/register", status_code=201)
async def register(data: JSONBody[RegisterBody], conn: Conn) -> Response[dict]:
    email = data.email.strip().lower()
    full_name = data.full_name.strip()
    organisation = (data.organisation_name or "").strip() or None

    # Staff accs are created by an admin, no self registration available
    if data.role not in ("freelancer", "client"):
        raise DbRuleError("You can register as a freelancer or as a client")
    if not EMAIL_PATTERN.match(email):
        raise DbRuleError("Enter a valid email address")
    if len(data.password) < 8:
        raise DbRuleError("The password must be at least 8 characters long")
    if not full_name:
        raise DbRuleError("Enter your name")

    # The account and its profile row are created together or not at all.
    with db.transaction(conn):
        account_id = db.execute(
            conn,
            "INSERT INTO UserAccount (email, password_hash, role) VALUES (?, ?, ?)",
            (email, hash_password(data.password), data.role),
        )
        if data.role == "freelancer":
            db.execute(
                conn,
                "INSERT INTO Freelancer (account_id, full_name, headline, country) VALUES (?, ?, ?, ?)",
                (account_id, full_name, data.headline.strip(), data.country.strip()),
            )
        else:
            db.execute(
                conn,
                "INSERT INTO Client (account_id, contact_name, organisation_name, client_type, country) "
                "VALUES (?, ?, ?, ?, ?)",
                (account_id, full_name, organisation, "Organisation" if organisation else "Individual",
                 data.country.strip()),
            )

    user = load_user(conn, account_id)
    return _login_response(user, status_code=201)


@post("/auth/logout", status_code=200)
async def logout() -> Response[dict]:
    response = Response({"detail": "Logged out"}, status_code=200)
    response.delete_cookie(key=jwt_auth.key, path=jwt_auth.path)
    return response


@get("/auth/me")
async def me(request: UserRequest) -> dict:
    return request.user.to_dict()


def _login_response(user: CurrentUser, status_code: int) -> Response[dict]:
    """Build a response that has the user's info and sets the session cookie"""
    return jwt_auth.login(
        identifier=str(user.account_id),
        response_body=user.to_dict(),
        response_status_code=status_code,
    )


handlers = [login, register, logout, me]
