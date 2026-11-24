"""Passwords, login sessions and role checks"""

import hashlib
import hmac
import secrets
from dataclasses import asdict, dataclass
from datetime import timedelta
from typing import Any

from litestar.connection import ASGIConnection
from litestar.exceptions import PermissionDeniedException
from litestar.handlers.base import BaseRouteHandler
from litestar.security.jwt import JWTCookieAuth, Token

from app import config, db

# Passwords are never stored. We store a salted scrypt hash
_SCRYPT = {"n": 2**14, "r": 8, "p": 1, "dklen": 32}


def hash_password(plain: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(plain.encode("utf-8"), salt=salt, **_SCRYPT)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(plain: str, stored: str) -> bool:
    try:
        scheme, salt_hex, digest_hex = stored.split("$")
        if scheme != "scrypt":
            return False
        digest = hashlib.scrypt(plain.encode("utf-8"), salt=bytes.fromhex(salt_hex), **_SCRYPT)
    except ValueError:
        return False
    # compare_digest avoids leaking how many characters matched through timing.
    return hmac.compare_digest(digest.hex(), digest_hex)


# The logged-in user

@dataclass
class CurrentUser:
    account_id: int
    email: str
    role: str # freelancer | client | admin | manager
    freelancer_id: int | None # set when role is freelancer
    client_id: int | None # set when role is client
    staff_id: int | None # set when role is admin or manager
    display_name: str

    def to_dict(self) -> dict:
        return asdict(self)


def load_user(conn, account_id: int) -> CurrentUser | None:
    """Read a user from the database. Returns None if missing or deactivated."""
    row = db.query_one(
        conn,
        """
        SELECT ua.account_id, ua.email, ua.role, ua.is_active,
               f.freelancer_id, c.client_id, s.staff_id,
               COALESCE(f.full_name, c.contact_name, s.full_name, ua.email) AS display_name
          FROM UserAccount ua
          LEFT JOIN Freelancer f ON f.account_id = ua.account_id
          LEFT JOIN Client c     ON c.account_id = ua.account_id
          LEFT JOIN Staff s      ON s.account_id = ua.account_id
         WHERE ua.account_id = ?
        """,
        (account_id,),
    )
    if row is None or not row["is_active"]:
        return None
    return CurrentUser(
        account_id=row["account_id"],
        email=row["email"],
        role=row["role"],
        freelancer_id=row["freelancer_id"],
        client_id=row["client_id"],
        staff_id=row["staff_id"],
        display_name=row["display_name"],
    )


# Sessions: a signed token kept in an HTTP-only cookie

def _retrieve_user(token: Token, connection: ASGIConnection) -> CurrentUser | None:
    """Called on every request that carries a token.    """
    conn = db.connect()
    try:
        return load_user(conn, int(token.sub))
    except ValueError:
        return None
    finally:
        conn.close()


jwt_auth = JWTCookieAuth[CurrentUser, Token](
    retrieve_user_handler=_retrieve_user,
    token_secret=config.JWT_SECRET,
    default_token_expiration=timedelta(hours=12),
    # Routes that must work without being logged in.
    exclude=["/api/auth/login", "/api/auth/register", "/api/auth/logout", "/schema"],
)


# Role checks

def require_roles(*roles: str):
    """Build a guard that only lets the given roles through.    """

    def guard(connection: Any, _: BaseRouteHandler | None) -> None:
        if connection.user.role not in roles:
            raise PermissionDeniedException("Your account does not have access to this")

    return guard
