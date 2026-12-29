import asyncio
import tempfile
import unittest
from pathlib import Path

from src.play.check import check
from src.play.loader import PlayError, load
from src.play.run import run_sketch
from src.play.tables import render

ROWS = [{"a": "x", "n": 1, "ok": True}, {"a": "y,z", "n": 2.5, "ok": False}, {"a": None, "n": 30, "ok": None}]


class RenderTests(unittest.TestCase):
    def test_csv_has_a_header_quotes_where_needed_and_empty_nulls(self):
        self.assertEqual(render(ROWS, "csv", ["a", "n", "ok"]), 'a,n,ok\nx,1,true\n"y,z",2.5,false\n,30,\n')

    def test_csv_quotes_a_quote_and_a_newline(self):
        self.assertEqual(render([{"a": 'say "hi"\nnow'}], "csv", ["a"]), 'a\n"say ""hi""\nnow"\n')

    def test_text_is_aligned_with_a_rule_and_no_trailing_spaces(self):
        self.assertEqual(render(ROWS, "text", ["a", "n", "ok"]),
                         "a    n    ok\n---  ---  -----\nx    1    true\ny,z  2.5  false\n     30\n")

    def test_no_rows_gives_the_header_only(self):
        self.assertEqual(render([], "csv", ["a", "n"]), "a,n\n")
        self.assertEqual(render([], "text", ["a", "n"]), "a  n\n-  -\n")

    def test_jsonl_is_one_sorted_object_a_line(self):
        self.assertEqual(render([{"b": 1, "a": None}], "jsonl", None), '{"a": null, "b": 1}\n')

    def test_only_the_declared_columns_are_written_in_their_order(self):
        self.assertEqual(render([{"a": 1, "b": 2, "c": 3}], "csv", ["c", "a"]), "c,a\n3,1\n")


class Space(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def play(self, out: str):
        (self.dir / "in.jsonl").write_text('{"a": "x", "n": 1}\n{"a": "y", "n": 2}\n', encoding="utf-8")
        path = self.dir / "play.yaml"
        path.write_text("name: tiny\nstage:\n  rows: { kind: file, path: in.jsonl }\n  out: { kind: file, path: out.txt, access: write"
                        + out + " }\nscene:\n  initial: go\n  beats:\n    go: { do: { write: out }, with: { from: rows }, to: done }\n"
                        "    done: { final: true }\n", encoding="utf-8")
        return path

    def problems(self, out: str) -> str:
        return "\n".join(check(load(self.play(out))))


class CheckTests(Space):
    def test_a_good_format_passes(self):
        self.assertEqual(self.problems(", format: csv, columns: [a, n]"), "")
        self.assertEqual(self.problems(", format: jsonl"), "")
        self.assertEqual(self.problems(""), "")

    def test_an_unknown_format_names_the_nearest(self):
        self.assertIn("'csb' is not a format (csv, text or jsonl) (did you mean 'csv'?)", self.problems(", format: csb, columns: [a]"))

    def test_csv_and_text_need_columns_and_jsonl_refuses_them(self):
        self.assertIn("format csv needs `columns:`", self.problems(", format: csv"))
        self.assertIn("format text needs `columns:`", self.problems(", format: text"))
        self.assertIn("format jsonl takes no `columns:`", self.problems(", format: jsonl, columns: [a]"))

    def test_columns_without_a_format_are_refused(self):
        self.assertIn("`columns:` on a written file needs a `format:`", self.problems(", columns: [a]"))

    def test_columns_must_be_a_list_of_names(self):
        with self.assertRaises(PlayError):
            load(self.play(", format: csv, columns: 5"))


class RunTests(Space):
    def test_a_run_publishes_the_file_in_its_declared_format(self):
        sketch = load(self.play(", format: csv, columns: [n, a]"))
        result = asyncio.run(run_sketch(sketch, self.dir / "out", {}, announce=lambda _: None))
        self.assertEqual(result.outputs["out"].read_text(encoding="utf-8"), "n,a\n1,x\n2,y\n")
