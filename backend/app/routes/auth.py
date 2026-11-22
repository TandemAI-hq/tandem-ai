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

@dataclass
class LoginBody:
    email: str
    password: str


@post("/auth/login", status_code=200)
async def login(data: JSONBody[LoginBody], conn: Conn) -> Response[dict]:
    account = db.query_one(
        conn,
        "SELECT account_id, password_hash FROM UserAccount WHERE email = ?",
        (data.email,),
    )
    if account is None or not verify_password(data.password, account["password_hash"]):
        raise NotAuthorizedException("Incorrect email or password")

    user = load_user(conn, account["account_id"])
    return _login_response(user, status_code=200)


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


handlers = [login, logout, me]
