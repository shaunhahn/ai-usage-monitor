import os

import psycopg
from psycopg.rows import dict_row

SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    app_name TEXT NOT NULL,
    model TEXT NOT NULL,
    latency_ms INTEGER NOT NULL,
    input_tokens INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    cost_usd NUMERIC(12, 8) NOT NULL DEFAULT 0,
    success BOOLEAN NOT NULL,
    error TEXT
);
CREATE INDEX IF NOT EXISTS requests_created_at ON requests (created_at);
"""


def connect():
    # Neon's pooled connection does not support prepared statements
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row, prepare_threshold=None)


def create_tables():
    with connect() as connection:
        connection.execute(SCHEMA)


def save_request(record):
    columns = ", ".join(record)
    placeholders = ", ".join(f"%({name})s" for name in record)
    with connect() as connection:
        connection.execute(f"INSERT INTO requests ({columns}) VALUES ({placeholders})", record)


def count_today():
    with connect() as connection:
        row = connection.execute(
            "SELECT COUNT(*) AS total FROM requests WHERE created_at >= date_trunc('day', now())"
        ).fetchone()
    return row["total"]


def recent_requests(limit):
    with connect() as connection:
        return connection.execute(
            "SELECT * FROM requests ORDER BY created_at DESC LIMIT %s", (limit,)
        ).fetchall()