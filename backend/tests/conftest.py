"""Shared test fixtures and small factories for building test data."""

import itertools

import pytest

from app import db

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
