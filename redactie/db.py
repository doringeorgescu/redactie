"""Accesul la Postgres (Neon)."""

import sys

import psycopg

from redactie import settings


def connect() -> psycopg.Connection:
    # prepare_threshold=None: conexiunea pooled (PgBouncer) nu se împacă sigur cu
    # instrucțiunile pregătite automat de psycopg.
    return psycopg.connect(
        settings.require("DATABASE_URL"), connect_timeout=15, prepare_threshold=None
    )


def init() -> list[str]:
    schema = (settings.ROOT / "db" / "schema.sql").read_text(encoding="utf-8")
    with connect() as conn:  # commit la ieșirea fără erori, rollback altfel
        conn.execute(schema)
        rows = conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY 1"
        ).fetchall()
    return [row[0] for row in rows]


if __name__ == "__main__":
    if sys.argv[1:] != ["init"]:
        raise SystemExit("Folosire: python -m redactie.db init")
    print("Tabele:", ", ".join(init()))
