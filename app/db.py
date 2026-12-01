"""MySQL data access layer. Every value is sent as a query parameter."""

from __future__ import annotations

from typing import Any

import mysql.connector
from mysql.connector import errorcode

from .config import DbConfig
from .tables import LOOKUPS, TableSpec

# MySQL / MariaDB error numbers translated into messages for clinic staff.
_FRIENDLY_ERRORS = {
    errorcode.ER_ROW_IS_REFERENCED_2: (
        "This record is still used elsewhere (for example by an appointment), "
        "so it cannot be deleted."
    ),
    errorcode.ER_NO_REFERENCED_ROW_2: "A selected related record no longer exists.",
    errorcode.ER_DUP_ENTRY: "A record with the same unique value already exists.",
    errorcode.ER_DATA_TOO_LONG: "One of the values is too long.",
    errorcode.ER_BAD_NULL_ERROR: "A required value is missing.",
    3819: "A value is outside the allowed range.",  # MySQL CHECK constraint
    4025: "A value is outside the allowed range.",  # MariaDB CHECK constraint
}


class DatabaseOperationError(Exception):
    """A database problem described in plain language."""

    def __init__(self, message: str, errno: int | None = None):
        super().__init__(message)
        self.errno = errno


def _translate(exc: mysql.connector.Error) -> DatabaseOperationError:
    errno = getattr(exc, "errno", None)
    if errno == errorcode.ER_DUP_ENTRY and "uq_dentist_slot" in str(exc):
        message = "This dentist already has an appointment at that date and time."
    else:
        message = _FRIENDLY_ERRORS.get(errno, f"Database error: {getattr(exc, 'msg', exc)}")
    return DatabaseOperationError(message, errno)


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class Database:
    def __init__(self, config: DbConfig):
        self.config = config
        self._conn = None

    # -- connection -----------------------------------------------------------
    def connect(self) -> None:
        try:
            self._conn = mysql.connector.connect(
                host=self.config.host,
                port=self.config.port,
                user=self.config.user,
                password=self.config.password,
                database=self.config.database,
                autocommit=False,
            )
        except mysql.connector.Error as exc:
            raise DatabaseOperationError(
                f"Could not connect to MySQL database '{self.config.database}' "
                f"at {self.config.host}:{self.config.port}: {getattr(exc, 'msg', exc)}",
                getattr(exc, "errno", None),
            ) from exc

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def _connection(self):
        if self._conn is None:
            self.connect()
        else:
            try:
                self._conn.ping(reconnect=True, attempts=2, delay=1)
            except mysql.connector.Error as exc:
                raise _translate(exc) from exc
        return self._conn

    # -- generic helpers ------------------------------------------------------
    def fetch_all(self, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        conn = self._connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute(sql, params)
                rows = cursor.fetchall()
            finally:
                cursor.close()
            conn.commit()  # end the read transaction so later reads see fresh data
            return rows
        except mysql.connector.Error as exc:
            raise _translate(exc) from exc

    def execute(self, sql: str, params: tuple = ()) -> tuple[int, int]:
        """Run one write statement in a transaction. Returns (rowcount, lastrowid)."""
        conn = self._connection()
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            conn.commit()
            return cursor.rowcount, cursor.lastrowid
        except mysql.connector.Error as exc:
            conn.rollback()
            raise _translate(exc) from exc
        finally:
            cursor.close()

    def scalar(self, sql: str, params: tuple = ()) -> Any:
        rows = self.fetch_all(sql, params)
        return next(iter(rows[0].values())) if rows else None

    # -- table operations -----------------------------------------------------
    def list_rows(self, spec: TableSpec, search: str | None = None) -> list[dict[str, Any]]:
        columns = ", ".join(column for column, _ in spec.list_columns)
        sql = f"SELECT {columns} FROM {spec.list_source}"
        params: tuple = ()
        if search:
            searchable = ", ".join(
                f"CAST({column} AS CHAR)" for column, _ in spec.list_columns
            )
            sql += f" WHERE CONCAT_WS(' ', {searchable}) LIKE %s"
            params = (f"%{_escape_like(search.strip())}%",)
        sql += f" ORDER BY {spec.order_by}"
        return self.fetch_all(sql, params)

    def get_row(self, spec: TableSpec, record_id: int) -> dict[str, Any] | None:
        columns = ", ".join([spec.primary_key, *spec.columns])
        rows = self.fetch_all(
            f"SELECT {columns} FROM {spec.table} WHERE {spec.primary_key} = %s",
            (record_id,),
        )
        return rows[0] if rows else None

    def insert(self, spec: TableSpec, values: dict[str, Any]) -> int:
        columns = spec.columns
        placeholders = ", ".join(["%s"] * len(columns))
        _, new_id = self.execute(
            f"INSERT INTO {spec.table} ({', '.join(columns)}) VALUES ({placeholders})",
            tuple(values[column] for column in columns),
        )
        return new_id

    def update(self, spec: TableSpec, record_id: int, values: dict[str, Any]) -> bool:
        assignments = ", ".join(f"{column} = %s" for column in spec.columns)
        self.execute(
            f"UPDATE {spec.table} SET {assignments} WHERE {spec.primary_key} = %s",
            (*(values[column] for column in spec.columns), record_id),
        )
        return self.get_row(spec, record_id) is not None

    def delete(self, spec: TableSpec, record_id: int) -> bool:
        deleted, _ = self.execute(
            f"DELETE FROM {spec.table} WHERE {spec.primary_key} = %s", (record_id,)
        )
        return deleted > 0

    def lookup(self, name: str) -> list[tuple[int, str]]:
        """(id, label) pairs for a foreign-key drop-down."""
        return [tuple(row.values()) for row in self.fetch_all(LOOKUPS[name])]

    def dashboard_counts(self) -> dict[str, int]:
        row = self.fetch_all(
            "SELECT (SELECT COUNT(*) FROM Patient) AS Patients, "
            "(SELECT COUNT(*) FROM Dentist) AS Dentists, "
            "(SELECT COUNT(*) FROM Appointment WHERE Status = 'Pending') AS Pending, "
            "(SELECT COUNT(*) FROM Treatment) AS Treatments"
        )[0]
        return {key: int(value) for key, value in row.items()}
