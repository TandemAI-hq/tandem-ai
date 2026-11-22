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
