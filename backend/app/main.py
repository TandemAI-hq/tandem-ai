"""The web application"""

import os
from collections.abc import Iterator
from typing import Any

from litestar import Litestar, Request, Response, Router
from litestar.di import Provide

from app import config, db
from app.db import DbRuleError, NotFoundError, NotOwnerError
from app.routes import (
    admin, ai, auth, catalogue, clients, dashboard, disputes, freelancers,
    payments, projects, proposals, reports, reviews,
)
from app.security import jwt_auth


def provide_conn() -> Iterator[Any]:
    """Gives each request its own database connection.    """
    conn = db.connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def handle_rule_error(_: Request, error: DbRuleError) -> Response[dict]:
    """Turn a broken rule into a clear reply"""
    if isinstance(error, NotOwnerError):
        status_code = 403
    elif isinstance(error, NotFoundError):
        status_code = 404
    else:
        status_code = 400
    return Response({"status_code": status_code, "detail": str(error)}, status_code=status_code)


def create_database_if_missing() -> None:
    if config.DB_ENGINE == "sqlite" and not os.path.exists(config.DB_PATH):
        db.init_db()


ROUTE_HANDLERS = [
    *auth.handlers,
    *catalogue.handlers,
    *freelancers.handlers,
    *clients.handlers,
    *projects.handlers,
    *proposals.handlers,
    *dashboard.handlers,
    *payments.handlers,
    *reviews.handlers,
    *disputes.handlers,
    *admin.handlers,
    *reports.handlers,
    *ai.handlers,
]


def create_app() -> Litestar:
    api = Router(path="/api", route_handlers=ROUTE_HANDLERS)
    return Litestar(
        route_handlers=[api],
        dependencies={"conn": Provide(provide_conn)},
        exception_handlers={DbRuleError: handle_rule_error},
        on_app_init=[jwt_auth.on_app_init],
        on_startup=[create_database_if_missing],
    )


app = create_app()
