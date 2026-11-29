import pytest

from app import db
from tests.conftest import make_client, make_freelancer, make_project, make_proposal

TABLES = [
    "UserAccount", "Freelancer", "Client", "Staff", "SkillCategory", "AISkill", "AIService",
    "FreelancerSkill", "FreelancerService", "Project", "ProjectSkill", "Proposal",
    "Assignment", "Payment", "Review", "Dispute",
]


def test_all_sixteen_tables_exist(conn):
    rows = db.query(conn, "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")
    assert sorted(r["name"] for r in rows) == sorted(TABLES)


def test_seeded_tables_have_ten_rows(seeded_conn):
    for table in TABLES:
        count = db.query_one(seeded_conn, f"SELECT COUNT(*) AS n FROM {table}")["n"]
        if table == "SkillCategory":
            assert count == 6
        elif table == "Staff":
            assert count == 2
        else:
            assert count >= 10, f"{table} has only {count} rows"


def test_seed_covers_every_status(seeded_conn):
    def values(table, column):
        return {r[column] for r in db.query(seeded_conn, f"SELECT DISTINCT {column} FROM {table}")}

    assert values("Project", "status") == {"Open", "In Progress", "Completed", "Cancelled"}
    assert values("Proposal", "status") == {"Pending", "Accepted", "Rejected", "Withdrawn"}
    assert values("Assignment", "payment_status") == {"Unpaid", "Partially Paid", "Paid"}
    assert values("Payment", "status") == {"Completed", "Pending", "Failed"}
    assert values("Dispute", "status") == {"Open", "Under Review", "Resolved", "Rejected"}
    assert values("Review", "direction") == {"ClientToFreelancer", "FreelancerToClient"}
    assert values("UserAccount", "role") == {"freelancer", "client", "admin", "manager"}


def test_seed_totals_are_consistent(seeded_conn):
    rows = db.query(
        seeded_conn,
        "SELECT a.assignment_id, a.amount_paid, "
        "  (SELECT COALESCE(SUM(p.amount), 0) FROM Payment p "
        "   WHERE p.assignment_id = a.assignment_id AND p.status = 'Completed') AS paid "
        "FROM Assignment a",
    )
    for row in rows:
        assert round(row["amount_paid"], 2) == round(row["paid"], 2), row


def test_seed_reviews_are_only_on_completed_projects(seeded_conn):
    row = db.query_one(
        seeded_conn,
        "SELECT COUNT(*) AS n FROM Review r JOIN Project p ON p.project_id = r.project_id "
        "WHERE p.status <> 'Completed'",
    )
    assert row["n"] == 0


def test_duplicate_proposal_rejected(conn):
    client_id = make_client(conn)
    freelancer_id = make_freelancer(conn)
    project_id = make_project(conn, client_id)
    make_proposal(conn, project_id, freelancer_id)
    with pytest.raises(db.DbRuleError, match="already submitted a proposal"):
        make_proposal(conn, project_id, freelancer_id)


def test_rating_out_of_range_rejected(conn):
    client_id = make_client(conn)
    project_id = make_project(conn, client_id, status="Completed")
    with pytest.raises(db.DbRuleError):
        db.execute(
            conn,
            "INSERT INTO Review (project_id, direction, rating, comment) VALUES (?, 'ClientToFreelancer', 6, '')",
            (project_id,),
        )


def test_negative_budget_rejected(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError):
        make_project(conn, client_id, budget=-5)


def test_foreign_keys_are_enforced(conn):
    with pytest.raises(db.DbRuleError):
        db.execute(
            conn,
            "INSERT INTO Freelancer (account_id, full_name, headline, bio, hourly_rate, country, experience_years) "
            "VALUES (9999, 'Ghost', '', '', 10, 'X', 1)",
        )
