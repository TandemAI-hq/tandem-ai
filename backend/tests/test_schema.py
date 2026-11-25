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
