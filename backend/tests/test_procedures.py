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


# --- sp_register_project -----------------------------------------------------

def test_register_project_creates_project_and_skills(conn):
    client_id = make_client(conn)
    project_id = sp.sp_register_project(conn, client_id, "Churn model", "Predict churn", 1, 1500.0, FUTURE, [1, 2])
    project = _row(conn, "Project", "project_id", project_id)
    assert (project["status"], project["budget"], project["client_id"]) == ("Open", 1500.0, client_id)
    assert _count(conn, "ProjectSkill") == 2


def test_register_project_requires_at_least_one_skill(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError, match="at least one skill"):
        sp.sp_register_project(conn, client_id, "T", "D", 1, 1500.0, FUTURE, [])
    assert _count(conn, "Project") == 0


def test_register_project_unknown_skill_rolls_back(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError):
        sp.sp_register_project(conn, client_id, "T", "D", 1, 1500.0, FUTURE, [1, 9999])
    assert _count(conn, "Project") == 0
    assert _count(conn, "ProjectSkill") == 0


def test_register_project_unknown_service_rejected(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError):
        sp.sp_register_project(conn, client_id, "T", "D", 9999, 1500.0, FUTURE, [1])
    assert _count(conn, "Project") == 0


def test_register_project_deadline_in_past_rejected(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError, match="deadline"):
        sp.sp_register_project(conn, client_id, "T", "D", 1, 1500.0, "2020-01-01", [1])
    assert _count(conn, "Project") == 0


def test_register_project_blank_title_or_bad_budget_rejected(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError):
        sp.sp_register_project(conn, client_id, "   ", "D", 1, 1500.0, FUTURE, [1])
    with pytest.raises(db.DbRuleError):
        sp.sp_register_project(conn, client_id, "T", "D", 1, 0, FUTURE, [1])
    assert _count(conn, "Project") == 0
