"""Create the database and load the schema, sample data and views.

    python -m app.setup_db            # asks for confirmation
    python -m app.setup_db --yes      # no prompt (e.g. in scripts)
    python -m app.setup_db --no-seed  # empty tables, no sample data

Works on Windows, macOS and Linux without the `mysql` command-line client.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import mysql.connector

from .config import PROJECT_ROOT, DbConfig, load_config

SQL_DIR = PROJECT_ROOT / "sql"
SCHEMA_FILES = ("01_schema.sql", "02_seed_data.sql", "03_views.sql")
_DB_NAME = re.compile(r"^[A-Za-z0-9_]{1,64}$")


def split_statements(sql: str) -> list[str]:
    """Split a script on semicolons, ignoring `--` comments and quoted text."""
    statements: list[str] = []
    current: list[str] = []
    quote: str | None = None
    i = 0
    while i < len(sql):
        char = sql[i]
        if quote:
            current.append(char)
            if char == "\\" and i + 1 < len(sql):
                current.append(sql[i + 1])
                i += 1
            elif char == quote:
                quote = None
        elif char in ("'", '"', "`"):
            quote = char
            current.append(char)
        elif sql.startswith("--", i):
            newline = sql.find("\n", i)
            i = len(sql) if newline == -1 else newline
            continue
        elif char == ";":
            statement = "".join(current).strip()
            if statement:
                statements.append(statement)
            current = []
        else:
            current.append(char)
        i += 1
    tail = "".join(current).strip()
    if tail:
        statements.append(tail)
    return statements


def run_script(cursor, path: Path) -> None:
    for statement in split_statements(path.read_text(encoding="utf-8")):
        cursor.execute(statement)


def setup_database(config: DbConfig, seed: bool = True) -> None:
    if not _DB_NAME.match(config.database):
        raise ValueError(f"Invalid database name: {config.database!r}")
    conn = mysql.connector.connect(
        host=config.host, port=config.port, user=config.user, password=config.password
    )
    try:
        cursor = conn.cursor()
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{config.database}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cursor.execute(f"USE `{config.database}`")
        for name in SCHEMA_FILES:
            if name == "02_seed_data.sql" and not seed:
                continue
            run_script(cursor, SQL_DIR / name)
        conn.commit()
        cursor.close()
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--yes", action="store_true", help="skip the confirmation prompt")
    parser.add_argument("--no-seed", action="store_true", help="do not load sample data")
    args = parser.parse_args(argv)

    config = load_config()
    target = f"'{config.database}' on {config.host}:{config.port}"
    if not args.yes:
        answer = input(
            f"This drops and recreates all project tables in {target}. Continue? [y/N] "
        )
        if answer.strip().lower() not in ("y", "yes"):
            print("Cancelled.")
            return 1
    try:
        setup_database(config, seed=not args.no_seed)
    except mysql.connector.Error as exc:
        print(f"Setup failed: {getattr(exc, 'msg', exc)}", file=sys.stderr)
        return 1
    print(f"Database {target} is ready.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
