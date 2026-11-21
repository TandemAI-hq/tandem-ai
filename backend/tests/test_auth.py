import pytest
from litestar.exceptions import PermissionDeniedException

from app import security
from tests.conftest import fetch_one, login, run_sql


def test_password_hash_round_trip():
    stored = security.hash_password("s3cret-pass")
    assert stored.startswith("scrypt$")
    assert security.verify_password("s3cret-pass", stored)
    assert not security.verify_password("wrong", stored)
    assert not security.verify_password("s3cret-pass", "not-a-real-hash")
    # Each hash gets its own random salt.
    assert security.hash_password("s3cret-pass") != stored
