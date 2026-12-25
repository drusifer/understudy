import tempfile
import unittest
from pathlib import Path

from src.play.sql import query


class SqlTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def test_a_decimal_comes_back_as_a_number(self):
        self.assertEqual(query(self.dir, "SELECT 4.50::DECIMAL(5,2) AS amount", {}), [{"amount": 4.5}])

    def test_a_date_comes_back_as_iso_text(self):
        self.assertEqual(query(self.dir, "SELECT DATE '2026-03-01' AS day", {}), [{"day": "2026-03-01"}])

    def test_a_list_comes_back_element_by_element(self):
        rows = query(self.dir, "SELECT [DATE '2026-03-01', DATE '2026-03-02'] AS days", {})
        self.assertEqual(rows, [{"days": ["2026-03-01", "2026-03-02"]}])

    def test_a_table_is_loaded_from_its_rows_and_empty_values_are_dropped(self):
        people = [{"name": "a", "note": None}, {"name": "b", "note": "x"}]
        rows = query(self.dir, "SELECT name, note FROM people ORDER BY name", {"people": people})
        self.assertEqual(rows, [{"name": "a"}, {"name": "b", "note": "x"}])


if __name__ == "__main__":
    unittest.main()
