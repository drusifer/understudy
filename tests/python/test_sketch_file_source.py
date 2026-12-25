import tempfile
import unittest
from pathlib import Path

from src.play.sources.file import read_csv, read_rows


class FileSourceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def test_a_csv_has_its_header_row_as_field_names_and_text_values(self):
        path = self.dir / "export.csv"
        path.write_text("﻿Date,Merchant,Amount\n2026-03-01,\"Dunkin', Inc\",-4.50\n2026-03-02,Store,\n", encoding="utf-8")
        self.assertEqual(read_csv(path), [
            {"Date": "2026-03-01", "Merchant": "Dunkin', Inc", "Amount": "-4.50"},
            {"Date": "2026-03-02", "Merchant": "Store", "Amount": ""}])

    def test_blank_lines_in_a_jsonl_file_are_skipped(self):
        path = self.dir / "a.jsonl"
        path.write_text('{"n": 1}\n\n   \n{"n": 2}\n', encoding="utf-8")
        self.assertEqual(read_rows(path), [{"n": 1}, {"n": 2}])

    def test_a_jsonl_line_that_is_not_an_object_is_named_by_its_number(self):
        path = self.dir / "a.jsonl"
        path.write_text('{"n": 1}\n[1, 2]\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "a.jsonl line 2 is not a JSON object"):
            read_rows(path)

    def test_a_csv_that_is_not_text_is_refused_by_name(self):
        path = self.dir / "a.csv"
        path.write_bytes(b"n\n\xff\xfe\n")
        with self.assertRaisesRegex(ValueError, "a.csv is not a readable CSV file"):
            read_csv(path)

    def test_the_name_picks_the_format(self):
        (self.dir / "a.csv").write_text("n\n1\n", encoding="utf-8")
        (self.dir / "a.jsonl").write_text('{"n": 1}\n', encoding="utf-8")
        self.assertEqual(read_rows(self.dir / "a.csv"), [{"n": "1"}])
        self.assertEqual(read_rows(self.dir / "a.jsonl"), [{"n": 1}])


if __name__ == "__main__":
    unittest.main()
