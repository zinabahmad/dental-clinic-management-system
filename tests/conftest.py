"""Integration-test fixtures.

The tests need a running MySQL / MariaDB server. They use the connection
settings from the environment / .env file but always work in a separate
database (TEST_DB_NAME, default ``dental_clinic_test``) that is dropped and
recreated, so application data is never touched. If no server is reachable
the tests are skipped.
"""

from __future__ import annotations

import os

import mysql.connector
import pytest

from app.config import load_config
from app.db import Database
from app.setup_db import setup_database

TEST_DB_NAME = os.getenv("TEST_DB_NAME", "dental_clinic_test")


@pytest.fixture(scope="session")
def test_config():
    config = load_config().with_database(TEST_DB_NAME)
    if config.database == load_config().database:
        pytest.exit("TEST_DB_NAME must differ from DB_NAME", returncode=2)
    try:
        mysql.connector.connect(
            host=config.host, port=config.port, user=config.user,
            password=config.password,
        ).close()
    except mysql.connector.Error as exc:
        pytest.skip(f"MySQL server not reachable: {exc}")
    yield config
    conn = mysql.connector.connect(
        host=config.host, port=config.port, user=config.user, password=config.password
    )
    conn.cursor().execute(f"DROP DATABASE IF EXISTS `{config.database}`")
    conn.close()


@pytest.fixture
def fresh_db(test_config):
    """Rebuild schema + sample data before each test, return a connected Database."""
    setup_database(test_config, seed=True)
    db = Database(test_config)
    db.connect()
    yield db
    db.close()
