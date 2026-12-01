"""Database configuration loaded from environment variables (or a .env file)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, replace
from pathlib import Path

try:  # python-dotenv is optional: plain environment variables also work.
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class DbConfig:
    host: str = "localhost"
    port: int = 3306
    user: str = "root"
    password: str = field(default="", repr=False)  # never printed or logged
    database: str = "dental_clinic"

    def with_database(self, database: str) -> "DbConfig":
        return replace(self, database=database)


def load_config(env_file: Path | None = None) -> DbConfig:
    """Read DB_HOST, DB_PORT, DB_USER, DB_PASSWORD and DB_NAME.

    Values already set in the environment take precedence over the .env file.
    """
    if load_dotenv is not None:
        load_dotenv(env_file or PROJECT_ROOT / ".env", override=False)

    defaults = DbConfig()
    raw_port = os.getenv("DB_PORT", str(defaults.port))
    try:
        port = int(raw_port)
    except ValueError:
        raise ValueError(f"DB_PORT must be a number, got {raw_port!r}") from None

    return DbConfig(
        host=os.getenv("DB_HOST", defaults.host),
        port=port,
        user=os.getenv("DB_USER", defaults.user),
        password=os.getenv("DB_PASSWORD", defaults.password),
        database=os.getenv("DB_NAME", defaults.database),
    )
