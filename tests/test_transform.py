import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from src.extract import extract, parse, SAMPLE
from src.transform import transform


class Cleaning(unittest.TestCase):
    def setUp(self):
        self.raw, _ = extract(sample=True)

    def test_cache_rejects_bad_download(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "hotels.csv"
            with patch("src.extract.RAW", path), patch("src.extract.urlopen") as remote:
                remote.return_value.__enter__.return_value.read.return_value = b"<html>oops</html>"
                with self.assertRaises(ValueError):
                    extract()
                self.assertFalse(path.exists())

    def test_small_file_cannot_be_presented_as_full_run(self):
        with self.assertRaisesRegex(ValueError, "snapshot"):
            parse(SAMPLE.read_bytes(), sample=False)

    def test_missing_is_distinct_from_zero(self):
        rows = transform(self.raw)
        self.assertTrue(pd.isna(rows.at[2, "total_guests"]))
        self.assertTrue(rows.at[2, "children_missing"])
        self.assertEqual(rows.at[2, "country"], "Unknown")
        self.assertEqual(rows.at[4, "total_guests"], 0)

    def test_flags_all_members_of_repeated_group(self):
        rows = transform(self.raw)
        self.assertEqual(rows.loc[rows.repeat_candidate, "source_row"].tolist(), [2, 7])
        self.assertEqual(len(rows), len(self.raw))

    def test_same_selected_fields_can_hide_distinct_records(self):
        self.raw["room_type"] = "A"
        self.raw.loc[6, "room_type"] = "B"
        self.assertFalse(transform(self.raw).repeat_candidate.any())

    def test_derived_columns_and_leap_day(self):
        rows = transform(self.raw)
        self.assertEqual(rows.at[7, "total_guests"], 3)
        self.assertEqual(rows.at[7, "total_nights"], 4)
        self.assertEqual(str(rows.at[0, "arrival"].date()), "2016-02-29")

    def test_impossible_date_fails(self):
        self.raw.loc[0, "arrival_date_year"] = "2015"
        with self.assertRaisesRegex(ValueError, "arrival date"):
            transform(self.raw)

    def test_invalid_values_fail(self):
        for key, value in [("is_canceled", "2"), ("children", "-1"), ("adults", "1.5"),
                           ("adr", "bad"), ("stays_in_week_nights", "-3")]:
            with self.subTest(field=key), self.assertRaises(ValueError):
                transform(self.raw.assign(**{key: value}))

    def test_input_is_preserved(self):
        copy = self.raw.copy()
        transform(self.raw)
        pd.testing.assert_frame_equal(self.raw, copy)
