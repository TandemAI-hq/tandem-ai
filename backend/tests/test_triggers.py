import pytest

from app import db
from tests.conftest import (
    make_assignment, make_client, make_freelancer, make_payment, make_project,
    make_proposal, set_project_status,
)


def _status(conn, table, key, value):
    return db.query_one(conn, f"SELECT * FROM {table} WHERE {key} = ?", (value,))


def test_review_before_completion_rejected(conn):
    project_id = make_project(conn, make_client(conn))
    make_assignment(conn, make_proposal(conn, project_id, make_freelancer(conn)))
    with pytest.raises(db.DbRuleError, match="Reviews can only be left on completed projects"):
        db.execute(
            conn,
            "INSERT INTO Review (project_id, direction, rating, comment) VALUES (?, 'ClientToFreelancer', 5, 'Great')",
            (project_id,),
        )


def test_review_on_completed_project_accepted(conn):
    project_id = make_project(conn, make_client(conn))
    make_assignment(conn, make_proposal(conn, project_id, make_freelancer(conn)))
    set_project_status(conn, project_id, "Completed")
    review_id = db.execute(
        conn,
        "INSERT INTO Review (project_id, direction, rating, comment) VALUES (?, 'ClientToFreelancer', 5, 'Great')",
        (project_id,),
    )
    assert review_id > 0
