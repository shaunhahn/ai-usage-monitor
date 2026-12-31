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


SUMMARY = """
SELECT
    COUNT(*) AS requests,
    COALESCE(ROUND(AVG(latency_ms) FILTER (WHERE success)), 0)::int AS avg_latency_ms,
    COALESCE(percentile_cont(0.95) WITHIN GROUP (ORDER BY latency_ms) FILTER (WHERE success), 0) AS p95_latency_ms,
    COALESCE(SUM(cost_usd), 0)::float AS cost_usd,
    COALESCE(100.0 * COUNT(*) FILTER (WHERE NOT success) / NULLIF(COUNT(*), 0), 0)::float AS failure_rate
FROM requests
WHERE created_at >= CURRENT_DATE - %(days)s + 1
"""

DAILY = """
SELECT
    to_char(day, 'YYYY-MM-DD') AS day,
    COUNT(r.id) FILTER (WHERE r.success) AS succeeded,
    COUNT(r.id) FILTER (WHERE NOT r.success) AS failed,
    COALESCE(SUM(r.cost_usd), 0)::float AS cost_usd
FROM generate_series(CURRENT_DATE - %(days)s + 1, CURRENT_DATE, INTERVAL '1 day') AS day
LEFT JOIN requests r ON r.created_at >= day AND r.created_at < day + INTERVAL '1 day'
GROUP BY day
ORDER BY day
"""


def statistics(days):
    with connect() as connection:
        summary = connection.execute(SUMMARY, {"days": days}).fetchone()
        daily = connection.execute(DAILY, {"days": days}).fetchall()
    return {"summary": summary, "daily": daily}
