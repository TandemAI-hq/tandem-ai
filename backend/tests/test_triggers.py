import pytest

from app import db
from tests.conftest import (
    make_assignment, make_client, make_freelancer, make_payment, make_project,
    make_proposal, set_project_status,
)


def _status(conn, table, key, value):
    return db.query_one(conn, f"SELECT * FROM {table} WHERE {key} = ?", (value,))


def test_assignment_sets_project_in_progress_and_resolves_proposals(conn):
    client_id = make_client(conn)
    project_id = make_project(conn, client_id)
    chosen = make_proposal(conn, project_id, make_freelancer(conn))
    other = make_proposal(conn, project_id, make_freelancer(conn))
    withdrawn = make_proposal(conn, project_id, make_freelancer(conn))
    db.execute(conn, "UPDATE Proposal SET status = 'Withdrawn' WHERE proposal_id = ?", (withdrawn,))
    conn.commit()

    make_assignment(conn, chosen)

    assert _status(conn, "Project", "project_id", project_id)["status"] == "In Progress"
    assert _status(conn, "Proposal", "proposal_id", chosen)["status"] == "Accepted"
    assert _status(conn, "Proposal", "proposal_id", other)["status"] == "Rejected"
    assert _status(conn, "Proposal", "proposal_id", withdrawn)["status"] == "Withdrawn"


def test_new_assignment_starts_unpaid(conn):
    project_id = make_project(conn, make_client(conn))
    assignment_id = make_assignment(conn, make_proposal(conn, project_id, make_freelancer(conn)))
    row = _status(conn, "Assignment", "assignment_id", assignment_id)
    assert row["amount_paid"] == 0
    assert row["payment_status"] == "Unpaid"


def test_payment_updates_amount_paid_and_status(conn):
    project_id = make_project(conn, make_client(conn))
    assignment_id = make_assignment(conn, make_proposal(conn, project_id, make_freelancer(conn), 1000.0))

    make_payment(conn, assignment_id, 400.0)
    row = _status(conn, "Assignment", "assignment_id", assignment_id)
    assert row["amount_paid"] == 400.0
    assert row["payment_status"] == "Partially Paid"

    make_payment(conn, assignment_id, 600.0)
    row = _status(conn, "Assignment", "assignment_id", assignment_id)
    assert row["amount_paid"] == 1000.0
    assert row["payment_status"] == "Paid"


def test_pending_payment_does_not_count(conn):
    project_id = make_project(conn, make_client(conn))
    assignment_id = make_assignment(conn, make_proposal(conn, project_id, make_freelancer(conn)))
    make_payment(conn, assignment_id, 400.0, status="Pending")
    make_payment(conn, assignment_id, 100.0, status="Failed")
    row = _status(conn, "Assignment", "assignment_id", assignment_id)
    assert row["amount_paid"] == 0
    assert row["payment_status"] == "Unpaid"


@pytest.mark.parametrize("status", ["In Progress", "Completed", "Cancelled"])
def test_proposal_on_non_open_project_rejected(conn, status):
    project_id = make_project(conn, make_client(conn), status=status)
    with pytest.raises(db.DbRuleError, match="Proposals can only be submitted for open projects"):
        make_proposal(conn, project_id, make_freelancer(conn))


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


def test_views_return_zero_rows_for_inactive_users(conn):
    freelancer_id = make_freelancer(conn)
    client_id = make_client(conn)

    f = db.query_one(conn, "SELECT * FROM vw_freelancer_project_summary WHERE freelancer_id = ?", (freelancer_id,))
    assert f is not None
    assert (f["proposals_sent"], f["projects_won"], f["projects_completed"]) == (0, 0, 0)
    assert f["total_earned"] == 0
    assert f["avg_rating"] == 0

    c = db.query_one(conn, "SELECT * FROM vw_client_project_summary WHERE client_id = ?", (client_id,))
    assert c is not None
    assert (c["total_projects"], c["total_spent"]) == (0, 0)


def test_views_summarise_a_paid_completed_project(conn):
    client_id = make_client(conn)
    freelancer_id = make_freelancer(conn)
    project_id = make_project(conn, client_id)
    assignment_id = make_assignment(conn, make_proposal(conn, project_id, freelancer_id, 1000.0))
    make_payment(conn, assignment_id, 400.0)
    set_project_status(conn, project_id, "Completed")
    db.execute(
        conn,
        "INSERT INTO Review (project_id, direction, rating, comment) VALUES (?, 'ClientToFreelancer', 4, 'Good')",
        (project_id,),
    )
    conn.commit()

    f = db.query_one(conn, "SELECT * FROM vw_freelancer_project_summary WHERE freelancer_id = ?", (freelancer_id,))
    assert (f["proposals_sent"], f["projects_won"], f["projects_completed"]) == (1, 1, 1)
    assert f["total_earned"] == 360.0  # 400 paid minus the 10% platform fee
    assert f["avg_rating"] == 4.0

    c = db.query_one(conn, "SELECT * FROM vw_client_project_summary WHERE client_id = ?", (client_id,))
    assert (c["total_projects"], c["completed_projects"], c["total_spent"]) == (1, 1, 400.0)

    p = db.query_one(conn, "SELECT * FROM vw_project_payment_summary WHERE project_id = ?", (project_id,))
    assert (p["agreed_amount"], p["amount_paid"], p["outstanding_amount"]) == (1000.0, 400.0, 600.0)
    assert p["payment_status"] == "Partially Paid"

    s = db.query_one(conn, "SELECT * FROM vw_service_report WHERE service_id = 1")
    assert (s["project_count"], s["completed_count"], s["total_budget"]) == (1, 1, 1000.0)

    m = db.query_one(conn, "SELECT * FROM vw_monthly_revenue WHERE revenue_month = '2026-03'")
    assert (m["payment_count"], m["total_payments"], m["platform_revenue"]) == (1, 400.0, 40.0)
