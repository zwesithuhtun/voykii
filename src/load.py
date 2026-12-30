"""Load and reconcile one snapshot. A failure anywhere rolls back the refresh."""
import io
import os

import psycopg
from psycopg import sql

from .extract import ROOT

COLUMNS = ["source_row", "repeat_candidate", "hotel", "channel", "country",
           "arrival", "lead_days", "status", "is_canceled", "children_missing",
           "agent_missing", "total_guests", "total_nights", "adr"]
REPORTS = {
    "hotel_summary": "SELECT * FROM hotel_summary ORDER BY hotel",
    "monthly": "SELECT * FROM monthly ORDER BY arrival_month, hotel",
    "channel_mix": "SELECT * FROM channel_mix ORDER BY bookings DESC, channel",
    "country_mix": "SELECT * FROM country_mix ORDER BY bookings DESC, country",
    "quality": "SELECT * FROM quality",
}


def query_file(name):
    return (ROOT / "sql" / name).read_text(encoding="utf-8")


def load(frame, digest, schema="voykii"):
    if frame.empty:
        raise ValueError("Refusing to replace the warehouse with zero rows")
    if schema not in ("voykii", "voykii_example") and not schema.startswith("voykii_test_"):
        raise ValueError("Expected a dedicated Voykii schema")
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (schema,))
        identifier = sql.Identifier(schema)
        conn.execute(sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(identifier))
        conn.execute(sql.SQL("SET LOCAL search_path TO {}, pg_catalog").format(identifier))
        conn.execute(query_file("schema.sql"))
        stream = io.StringIO()
        frame.to_csv(stream, index=False, header=False, columns=COLUMNS,
                     date_format="%Y-%m-%d", lineterminator="\n")
        stream.seek(0)
        with conn.cursor().copy("COPY stage FROM STDIN WITH (FORMAT CSV)") as copy:
            while block := stream.read(65536):
                copy.write(block)
        conn.execute(query_file("load.sql"))
        conn.execute(query_file("analytics.sql"))
        actual = conn.execute("""
            SELECT hotel, count(*), sum(is_canceled::int), sum(total_nights)
            FROM booking_detail GROUP BY hotel ORDER BY hotel
        """).fetchall()
        expected = sorted((hotel, len(rows), int(rows.is_canceled.sum()), int(rows.total_nights.sum()))
                          for hotel, rows in frame.groupby("hotel"))
        if actual != expected:
            raise ValueError(f"Reconciliation failed: {actual} vs {expected}")
        conn.execute("""INSERT INTO load_log(source_sha256, records, canceled_flags)
                        VALUES (%s, %s, %s)""",
                     (digest, len(frame), int(frame.is_canceled.sum())))
        tables = {}
        for name, query in REPORTS.items():
            cursor = conn.execute(query)
            tables[name] = [dict(zip([col.name for col in cursor.description], row))
                            for row in cursor.fetchall()]
        return tables
