"""The SQL Server scripts cannot be run here, so these tests read them as text
and check they describe the same database as the SQLite scripts."""

import re

import pytest

from app import config

SQLITE_DIR = config.PROJECT_DIR / "database" / "sqlite"
MSSQL_DIR = config.PROJECT_DIR / "database" / "mssql"
MSSQL_FILES = ["01_schema.sql", "02_functions.sql", "03_triggers.sql", "04_views.sql", "05_procedures.sql", "06_seed.sql"]

COLUMN_TYPES = r"(?:INTEGER|TEXT|REAL|INT|NVARCHAR|DECIMAL|BIT|DATE|DATETIME2)"


def _read(folder, *names):
    return "\n".join((folder / name).read_text(encoding="utf-8") for name in names)


def _tables(sql):
    """{table name: [column names]} for every CREATE TABLE in the script."""
    tables = {}
    for match in re.finditer(r"CREATE TABLE (?:dbo\.)?(\w+)\s*\((.*?)\n\);", sql, flags=re.S):
        name, body = match.groups()
        tables[name] = re.findall(rf"^\s+(\w+)\s+{COLUMN_TYPES}\b", body, flags=re.M)
    return tables


def _names(sql, kind):
    return set(re.findall(rf"CREATE (?:OR ALTER )?{kind} (?:dbo\.)?(\w+)", sql))


def _constraints(sql):
    return set(re.findall(r"CONSTRAINT (\w+)", sql))


@pytest.mark.parametrize("name", MSSQL_FILES)
def test_every_mssql_file_says_it_is_untested(name):
    first_line = (MSSQL_DIR / name).read_text(encoding="utf-8").splitlines()[0]
    assert "UNTESTED: written for SQL Server, never executed." in first_line


def test_same_tables_and_columns():
    sqlite_tables = _tables(_read(SQLITE_DIR, "01_schema.sql"))
    mssql_tables = _tables(_read(MSSQL_DIR, "01_schema.sql"))
    assert len(sqlite_tables) == 16
    assert set(mssql_tables) == set(sqlite_tables)
    for table, columns in sqlite_tables.items():
        assert columns, f"no columns parsed for {table}"
        assert mssql_tables[table] == columns, table


def test_same_named_constraints():
    assert _constraints(_read(MSSQL_DIR, "01_schema.sql")) >= _constraints(_read(SQLITE_DIR, "01_schema.sql"))


def test_same_triggers_and_views():
    assert _names(_read(MSSQL_DIR, "03_triggers.sql"), "TRIGGER") == _names(_read(SQLITE_DIR, "02_triggers.sql"), "TRIGGER")
    assert len(_names(_read(SQLITE_DIR, "02_triggers.sql"), "TRIGGER")) == 4
    assert _names(_read(MSSQL_DIR, "04_views.sql"), "VIEW") == _names(_read(SQLITE_DIR, "03_views.sql"), "VIEW")
    assert len(_names(_read(SQLITE_DIR, "03_views.sql"), "VIEW")) == 5


def test_trigger_messages_match():
    sqlite_messages = set(re.findall(r"RAISE\(ABORT, '([^']+)'\)", _read(SQLITE_DIR, "02_triggers.sql")))
    mssql_triggers = _read(MSSQL_DIR, "03_triggers.sql")
    assert len(sqlite_messages) == 2
    for message in sqlite_messages:
        assert message in mssql_triggers


def test_every_python_procedure_and_function_has_a_tsql_twin():
    python_source = (config.BACKEND_DIR / "app" / "procedures.py").read_text(encoding="utf-8")
    python_names = set(re.findall(r"^def ((?:fn|sp)_\w+)", python_source, flags=re.M))
    functions = _names(_read(MSSQL_DIR, "02_functions.sql"), "FUNCTION")
    procedures = _names(_read(MSSQL_DIR, "05_procedures.sql"), "PROCEDURE")

    assert {n for n in python_names if n.startswith("fn_")} == functions
    assert {n for n in python_names if n.startswith("sp_")} == procedures
    assert len(functions) == 4 and len(procedures) == 10


def test_seed_data_is_the_same_in_both_engines():
    def data_lines(sql):
        lines = [line.strip().rstrip(",;") for line in sql.splitlines()]
        return [line for line in lines if line.startswith("(") or line.startswith("UPDATE ")]

    sqlite_lines = data_lines(_read(SQLITE_DIR, "04_seed.sql"))
    assert len(sqlite_lines) > 200
    assert data_lines(_read(MSSQL_DIR, "06_seed.sql")) == sqlite_lines


def test_tsql_ownership_checks_cannot_be_bypassed_with_null():
    """In T-SQL, `@owner <> NULL` is neither true nor false, so a NULL caller id
    would slip past a plain <> check. Each ownership check must test for NULL."""
    sql = _read(MSSQL_DIR, "05_procedures.sql")

    def body(name):
        return sql.split(f"CREATE OR ALTER PROCEDURE dbo.{name}")[1].split("\nGO")[0]

    assert "@client_id IS NULL OR @owner_id <> @client_id" in body("sp_accept_proposal")
    assert "@freelancer_id IS NULL OR @owner_id <> @freelancer_id" in body("sp_withdraw_proposal")
    for name in ("sp_complete_project", "sp_cancel_project"):
        assert "@actor_role IS NULL OR @actor_role NOT IN ('admin', 'client')" in body(name), name
