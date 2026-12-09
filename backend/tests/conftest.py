"""Shared test fixtures and small factories for building test data."""

import itertools
import os

import pytest

# The tests build throwaway SQLite databases. Force that engine here, before
# app.config is read, so a DB_ENGINE=mssql left in the terminal cannot break them.
os.environ["DB_ENGINE"] = "sqlite"

from app import db  # noqa: E402

_counter = itertools.count(1)


@pytest.fixture
def conn(tmp_path):
    """A fresh database with tables, triggers and views but no sample data."""
    path = str(tmp_path / "test.db")
    db.init_db(path, seed=False)
    connection = db.connect(path)
    yield connection
    connection.close()


@pytest.fixture
def seeded_conn(tmp_path):
    """A fresh database including the sample data."""
    path = str(tmp_path / "seeded.db")
    db.init_db(path, seed=True)
    connection = db.connect(path)
    yield connection
    connection.close()


def _make_account(conn, role):
    n = next(_counter)
    return db.execute(
        conn,
        "INSERT INTO UserAccount (email, password_hash, role) VALUES (?, ?, ?)",
        (f"{role}{n}@example.test", "not-a-real-hash", role),
    )


def ensure_catalogue(conn):
    """Create one category, one service and three skills (ids 1-3) if missing."""
    if db.query_one(conn, "SELECT category_id FROM SkillCategory"):
        return
    db.execute(conn, "INSERT INTO SkillCategory (category_name, description) VALUES ('Machine Learning', 'ML')")
    db.execute(
        conn,
        "INSERT INTO AIService (category_id, service_name, description, base_price) "
        "VALUES (1, 'Model Training', 'Train a model', 500)",
    )
    for name in ("Python", "PyTorch", "Scikit-learn"):
        db.execute(conn, "INSERT INTO AISkill (category_id, skill_name, description) VALUES (1, ?, '')", (name,))
    conn.commit()


def make_freelancer(conn, full_name="Test Freelancer", skill_ids=(), is_active=1):
    ensure_catalogue(conn)
    account_id = _make_account(conn, "freelancer")
    db.execute(conn, "UPDATE UserAccount SET is_active = ? WHERE account_id = ?", (is_active, account_id))
    freelancer_id = db.execute(
        conn,
        "INSERT INTO Freelancer (account_id, full_name, headline, bio, hourly_rate, country, experience_years) "
        "VALUES (?, ?, 'ML engineer', '', 40, 'Sri Lanka', 3)",
        (account_id, full_name),
    )
    for skill_id in skill_ids:
        db.execute(
            conn,
            "INSERT INTO FreelancerSkill (freelancer_id, skill_id, proficiency) VALUES (?, ?, 'Expert')",
            (freelancer_id, skill_id),
        )
    conn.commit()
    return freelancer_id


def make_client(conn, contact_name="Test Client"):
    ensure_catalogue(conn)
    account_id = _make_account(conn, "client")
    client_id = db.execute(
        conn,
        "INSERT INTO Client (account_id, contact_name, organisation_name, client_type, country) "
        "VALUES (?, ?, NULL, 'Individual', 'Sri Lanka')",
        (account_id, contact_name),
    )
    conn.commit()
    return client_id


def make_project(conn, client_id, budget=1000.0, skill_ids=None, status="Open"):
    ensure_catalogue(conn)
    project_id = db.execute(
        conn,
        "INSERT INTO Project (client_id, service_id, title, description, budget, posted_date, deadline, status) "
        "VALUES (?, 1, 'Test project', 'A project', ?, '2026-01-01', '2099-12-31', ?)",
        (client_id, budget, status),
    )
    for skill_id in skill_ids or [1]:
        db.execute(conn, "INSERT INTO ProjectSkill (project_id, skill_id) VALUES (?, ?)", (project_id, skill_id))
    conn.commit()
    return project_id


def make_proposal(conn, project_id, freelancer_id, bid_amount=1000.0):
    proposal_id = db.execute(
        conn,
        "INSERT INTO Proposal (project_id, freelancer_id, bid_amount, estimated_days, cover_letter) "
        "VALUES (?, ?, ?, 14, 'I can do this')",
        (project_id, freelancer_id, bid_amount),
    )
    conn.commit()
    return proposal_id


def make_assignment(conn, proposal_id):
    proposal = db.query_one(conn, "SELECT * FROM Proposal WHERE proposal_id = ?", (proposal_id,))
    assignment_id = db.execute(
        conn,
        "INSERT INTO Assignment (project_id, proposal_id, agreed_amount, platform_fee, start_date) "
        "VALUES (?, ?, ?, ?, '2026-02-01')",
        (proposal["project_id"], proposal_id, proposal["bid_amount"], round(proposal["bid_amount"] * 0.10, 2)),
    )
    conn.commit()
    return assignment_id


def make_payment(conn, assignment_id, amount, status="Completed"):
    payment_id = db.execute(
        conn,
        "INSERT INTO Payment (assignment_id, amount, method, status, payment_date) "
        "VALUES (?, ?, 'Card', ?, '2026-03-01 10:00:00')",
        (assignment_id, amount, status),
    )
    conn.commit()
    return payment_id


def set_project_status(conn, project_id, status):
    db.execute(conn, "UPDATE Project SET status = ? WHERE project_id = ?", (status, project_id))
    conn.commit()


# ---------------------------------------------------------------------------
# API testing helpers
# ---------------------------------------------------------------------------

DEMO_PASSWORD = "Password123!"


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A test client for the API, backed by a fresh database with sample data."""
    from litestar.testing import TestClient

    from app import config
    from app.main import create_app

    path = str(tmp_path / "api.db")
    monkeypatch.setattr(config, "DB_PATH", path)
    db.init_db(path, seed=True)
    with TestClient(app=create_app()) as test_client:
        test_client.db_path = path
        yield test_client


def login(client, email, password=DEMO_PASSWORD):
    """Log in as a user; the client keeps the session cookie for later calls."""
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()


def run_sql(client, sql, params=()):
    """Change the test database directly, behind the API's back."""
    connection = db.connect(client.db_path)
    try:
        db.execute(connection, sql, params)
        connection.commit()
    finally:
        connection.close()


def fetch_one(client, sql, params=()):
    connection = db.connect(client.db_path)
    try:
        return db.query_one(connection, sql, params)
    finally:
        connection.close()
