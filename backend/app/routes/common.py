"""Small pieces shared by every routes module."""

from typing import Any

from litestar import Request
from litestar.di import NamedDependency
from litestar.exceptions import PermissionDeniedException

from app.db import NotFoundError
from app.security import CurrentUser

# The database connection for the current request
Conn = NamedDependency[Any]

# The current request, whose `.user` is the logged in CurrentUser.
UserRequest = Request[CurrentUser, Any, Any]


def forbid(message: str = "You do not have access to this"):
    raise PermissionDeniedException(message)
