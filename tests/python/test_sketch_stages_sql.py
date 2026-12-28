import asyncio
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import duckdb

from src.play.registry import STAGES
from src.play.stages_sql import debian_rank, sql


def run(stage, directory, sketch_rows, *args, sketch=None, **kwargs):
    async def read(name):
        return sketch_rows[name]

    context = SimpleNamespace(read=read, directory=Path(directory), sketch=sketch or SimpleNamespace(sources={}))
    return asyncio.run(stage(context, *args, **kwargs))


class MapSqlTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = directory.name

    def sql(self, query, columns=None, **pieces):
        return run(sql, self.dir, pieces, list(pieces), query, columns)

    def test_both_stages_are_registered_with_their_with_keys(self):
        self.assertEqual(list(STAGES["map.sql"].params), ["sources", "sql", "columns"])
        self.assertEqual(list(STAGES["map.debian_rank"].params), ["source", "field", "into", "by"])

    def test_it_joins_pieces_and_keeps_the_select_order(self):
        a = [{"id": 1, "x": 2.0}, {"id": 2, "x": 3.0}]
        b = [{"id": 2, "y": "b"}, {"id": 1, "y": "a"}]
        rows = self.sql("SELECT b.y, a.id, a.x * 2 AS twice FROM a JOIN b USING (id) ORDER BY a.id", a=a, b=b)
        self.assertEqual(rows, [{"y": "a", "id": 1, "twice": 4.0}, {"y": "b", "id": 2, "twice": 6.0}])
        self.assertEqual(list(rows[0]), ["y", "id", "twice"])

    def test_a_null_column_is_kept(self):
        rows = self.sql("SELECT id, NULL AS note FROM a", a=[{"id": 1}])
        self.assertEqual(rows, [{"id": 1, "note": None}])

    def test_an_empty_piece_needs_columns_and_with_them_it_is_an_empty_table(self):
        with self.assertRaisesRegex(ValueError, "'gone' has no rows.*columns"):
            self.sql("SELECT count(*) AS n FROM gone", gone=[])
        rows = self.sql("SELECT count(*) AS n FROM gone", columns={"gone": ["cve"]}, gone=[])
        self.assertEqual(rows, [{"n": 0}])

    def test_columns_as_a_mapping_give_types(self):
        rows = self.sql("SELECT typeof(n) AS t, typeof(s) AS u FROM p", columns={"p": {"n": "integer", "s": "text"}},
                        p=[{"n": 1, "s": "x"}])
        self.assertEqual(rows, [{"t": "BIGINT", "u": "VARCHAR"}])

    def test_a_piece_the_stage_declares_gives_its_own_table_contract_even_when_empty(self):
        declared = SimpleNamespace(kind="file", config={"columns": {"n": {"type": "integer"}, "s": {}}})
        sketch = SimpleNamespace(sources={"p": declared})
        rows = run(sql, self.dir, {"p": []}, ["p"], "SELECT count(*) AS c FROM p WHERE n > 0 AND s = 'x'", sketch=sketch)
        self.assertEqual(rows, [{"c": 0}])

    def test_an_unknown_column_type_is_refused(self):
        with self.assertRaisesRegex(ValueError, "'size'.*one of"):
            self.sql("SELECT 1 AS x FROM p", columns={"p": {"n": "size"}}, p=[])

    def test_it_runs_on_one_thread(self):
        self.assertEqual(self.sql("SELECT current_setting('threads') AS n"), [{"n": 1}])

    def test_a_select_cannot_read_a_file(self):
        secret = Path(self.dir) / "secret.csv"
        secret.write_text("a\n1\n", encoding="utf-8")
        with self.assertRaises(duckdb.Error):
            self.sql(f"SELECT * FROM read_csv('{secret}')")

    def test_a_piece_name_that_is_not_a_plain_name_is_refused_and_reads_no_file(self):
        secret = Path(self.dir) / "secret.txt"
        secret.write_text("secret", encoding="utf-8")
        evil = f"x*') UNION ALL SELECT content FROM read_text('{secret}') --"
        with self.assertRaisesRegex(ValueError, "is not a name a SELECT can use"):
            self.sql("SELECT 1 AS n", **{evil: [{"a": 1}]})

    def test_a_declared_column_name_that_is_not_a_plain_name_is_refused(self):
        with self.assertRaisesRegex(ValueError, "'a\"b' is not a name a SELECT can use"):
            self.sql("SELECT 1 AS n", columns={"p": ['a"b']}, p=[])

    def test_the_staging_file_does_not_take_its_name_from_the_piece(self):
        self.sql("SELECT 1 AS n", p=[{"a": 1}])
        self.assertEqual([path.name for path in Path(self.dir).iterdir() if path.name.startswith(".")], [])

    def test_a_copy_cannot_write_a_file(self):
        target = Path(self.dir) / "out.csv"
        with self.assertRaises(duckdb.Error):
            self.sql(f"COPY (SELECT 1 AS x) TO '{target}'")
        self.assertFalse(target.exists())

    def test_the_lock_cannot_be_undone_from_sql(self):
        with self.assertRaises(duckdb.Error):
            self.sql("SET enable_external_access = true")


class DebianRankTests(unittest.TestCase):
    def rank(self, rows, **kwargs):
        async def read(name):
            return rows

        stage = SimpleNamespace(read=read)
        return [row["rank"] for row in asyncio.run(debian_rank(stage, "rows", "v", "rank", **kwargs))]

    def test_a_tilde_sorts_below_and_numbers_compare_as_numbers(self):
        rows = [{"v": "3.5.5-1~deb13u1"}, {"v": "3.5.4-1~deb13u1"}, {"v": "3.5.10-1"}, {"v": "3.5.5-1"}]
        self.assertEqual(self.rank(rows), [2, 1, 4, 3])

    def test_an_epoch_outranks_a_higher_upstream_version(self):
        self.assertEqual(self.rank([{"v": "1:1.0"}, {"v": "2.0"}]), [2, 1])

    def test_equal_versions_share_a_rank_and_rows_keep_their_fields(self):
        async def read(name):
            return [{"v": "1.0", "k": 1}, {"v": "1.00", "k": 2}, {"v": "1.1", "k": 3}]

        found = asyncio.run(debian_rank(SimpleNamespace(read=read), "rows", "v", "rank"))
        self.assertEqual(found, [{"v": "1.0", "k": 1, "rank": 1}, {"v": "1.00", "k": 2, "rank": 1},
                                 {"v": "1.1", "k": 3, "rank": 2}])

    def test_by_ranks_each_group_on_its_own(self):
        rows = [{"s": "a", "v": "2"}, {"s": "a", "v": "1"}, {"s": "b", "v": "9"}]
        self.assertEqual(self.rank(rows, by="s"), [2, 1, 1])


if __name__ == "__main__":
    unittest.main()
