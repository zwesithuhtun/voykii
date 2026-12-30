import os
import unittest
import uuid
from decimal import Decimal
from tempfile import TemporaryDirectory
from pathlib import Path

import psycopg
from psycopg import sql
from src.extract import extract
from src.transform import transform
from src.load import load
from src.pipeline import export, report


@unittest.skipUnless(os.getenv("DATABASE_URL"), "Set DATABASE_URL for PostgreSQL tests")
class Warehouse(unittest.TestCase):
    def setUp(self):
        self.schema = "voykii_test_" + uuid.uuid4().hex
        raw, self.digest = extract(sample=True)
        self.frame = transform(raw)
        self.tables = load(self.frame, self.digest, self.schema)

    def tearDown(self):
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            conn.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(self.schema)))

    def reload(self, frame):
        return load(frame, self.digest, self.schema)

    def test_replay_preserves_all_reports(self):
        self.assertEqual(self.tables, self.reload(self.frame))
        self.assertEqual(self.tables["quality"][0]["records"], 8)

    def test_replacement_removes_old_records(self):
        new = self.reload(self.frame.iloc[:3])
        self.assertEqual(new["quality"][0]["records"], 3)

    def test_failed_refresh_rolls_back_after_truncate(self):
        broken = self.frame.copy()
        broken.loc[0, "total_nights"] = -1
        with self.assertRaises(psycopg.errors.CheckViolation):
            self.reload(broken)
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            conn.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(self.schema)))
            counts = conn.execute("""SELECT count(*), sum(total_nights),
                                     (SELECT count(*) FROM load_log) FROM booking_detail""").fetchone()
            self.assertEqual(counts, (8, int(self.frame.total_nights.sum()), 1))

    def test_value_and_outcomes(self):
        city, resort = self.tables["hotel_summary"]
        self.assertEqual(city["estimated_value"], Decimal("361.50"))
        self.assertEqual(resort["estimated_value"], Decimal("580.00"))
        self.assertEqual((resort["no_shows"], resort["cancellations"]), (1, 0))
        self.assertEqual(city["flagged_pct"], Decimal("50.00"))
        self.assertEqual(self.tables["quality"][0]["negative_adr"], 1)

    def test_export_is_labeled(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            export(self.tables, folder, report(self.tables, self.digest, 0.5, True))
            self.assertEqual(len(list(folder.glob("*.csv"))), 5)
            self.assertIn("Synthetic example", (folder / "summary.md").read_text(encoding="utf-8"))
