import pytest

from app import db
from app import procedures as sp
from tests.conftest import (
    make_assignment, make_client, make_freelancer, make_payment, make_project,
    make_proposal, set_project_status,
)

FUTURE = "2099-12-31"


def _count(conn, table):
    return db.query_one(conn, f"SELECT COUNT(*) AS n FROM {table}")["n"]


def _row(conn, table, key, value):
    return db.query_one(conn, f"SELECT * FROM {table} WHERE {key} = ?", (value,))


def test_functions_return_zero_for_new_freelancer(conn):
    freelancer_id = make_freelancer(conn)
    assert sp.fn_freelancer_avg_rating(conn, freelancer_id) == 0.0
    assert sp.fn_freelancer_total_earnings(conn, freelancer_id) == 0.0
