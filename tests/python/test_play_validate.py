import asyncio
import io
import json
import tempfile
import time
import unittest
from pathlib import Path

from src.play import validate
from src.play.check import check
from src.play.cli import main
from src.play.loader import load
from src.play.sources.reader import Capture, Sources


class Space(unittest.TestCase):
    """A folder of tiny files and a play that reads some of them."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def file(self, name: str, text: str) -> Path:
        (self.dir / name).write_text(text, encoding="utf-8")
        return self.dir / name

    def jsonl(self, name: str, *rows) -> Path:
        return self.file(name, "".join(json.dumps(row) + "\n" for row in rows))

    def play(self, **files: dict) -> Path:
        """A play that reads each file by the name given (`hosts` reads hosts.jsonl, `costs_csv` reads costs.csv), with the
        columns given for it."""
        pieces = "".join(f"  {name}: {{ kind: file, path: {name.replace('_csv', '.csv') if name.endswith('_csv') else name + '.jsonl'}"
                         f"{', columns: ' + json.dumps(columns) if columns else ''} }}\n" for name, columns in files.items())
        return self.file("play.yaml", "name: tiny\nstage:\n" + pieces + "  out: { kind: file, path: out.jsonl, access: write }\n"
                         "scene:\n  initial: go\n  beats:\n    go: { do: { write: out }, with: { from: " + next(iter(files))
                         + " }, to: done }\n    done: { final: true }\n")

    def read(self, name: str, columns: dict, text: str):
        rows, found = validate.read(self.file(name, text), columns)
        return [row for _, row in rows], [f"{line}: {message}" for line, message in found]

    def problems(self, **files) -> list[str]:
        return validate.problems(load(self.play(**files)))


class ReadTests(Space):
    def test_csv_cells_become_their_types_and_a_blank_cell_is_null(self):
        columns = {"n": {"type": "number"}, "k": {"type": "integer"}, "b": {"type": "boolean"}, "d": {"type": "date"}, "t": {}}
        rows, found = self.read("a.csv", columns, "n,k,b,d,t\n1.5,2,true,2026-01-31,x\n,,,,\n")
        self.assertEqual(found, [])
        self.assertEqual(rows, [{"n": 1.5, "k": 2, "b": True, "d": "2026-01-31", "t": "x"},
                                {"n": None, "k": None, "b": None, "d": None, "t": None}])

    def test_jsonl_values_keep_their_types_and_a_wrong_one_is_named(self):
        _, found = self.read("a.jsonl", {"n": {"type": "number"}, "t": {}, "b": {"type": "boolean"}},
                             '{"n": "x", "t": 5, "b": "yes"}\n')
        self.assertEqual(found, ["1: n: 'x' is not a number", "1: t: 5 is not text", "1: b: 'yes' is not true or false"])

    def test_a_date_must_be_a_real_day(self):
        _, found = self.read("a.csv", {"d": {"type": "date"}}, "d\n2026-02-30\n31/01/2026\n")
        self.assertEqual(found, ["2: d: '2026-02-30' is not a date written YYYY-MM-DD",
                                 "3: d: '31/01/2026' is not a date written YYYY-MM-DD"])

    def test_required_blank_is_a_problem_and_a_default_fills_a_blank(self):
        columns = {"a": {"required": True}, "b": {"type": "integer", "default": 0}, "c": {"required": True, "default": "x"}}
        rows, found = self.read("a.csv", columns, "a,b,c\n,,\n")
        self.assertEqual(found, ["2: a: is required but blank"])
        self.assertEqual((rows[0]["b"], rows[0]["c"]), (0, "x"))

    def test_min_max_and_values_and_unique(self):
        columns = {"n": {"type": "number", "min": 0, "max": 1}, "s": {"values": ["open", "resolved"]}, "k": {"unique": True}}
        _, found = self.read("a.csv", columns, "n,s,k\n2,open,a\n-1,done,a\n")
        self.assertEqual(found, ["2: n: 2 is above the maximum 1",
                                 "3: n: -1 is below the minimum 0", "3: s: 'done' is not one of open, resolved",
                                 "3: k: 'a' repeats line 2"])

    def test_a_deeply_nested_line_is_a_problem_not_a_traceback(self):
        _, found = self.read("a.jsonl", {"host": {}}, "[" * 100_000 + "\n")
        self.assertEqual(len(found), 1)
        self.assertRegex(found[0], r"^1: is (not valid JSON|nested too deeply)")

    def test_a_long_list_of_bad_in_values_is_fast_and_still_names_the_nearest(self):
        valid = [f"mitigation-{n}" for n in range(1000)]
        self.file("controls.csv", "mitigation\n" + "".join(f"mitigaton-{n}\n" for n in range(1000)))
        self.file("mitigations.csv", "mitigation\n" + "".join(f"{value}\n" for value in valid))
        started = time.perf_counter()
        found = self.problems(controls_csv={"mitigation": {"in": "mitigations_csv.mitigation"}},
                              mitigations_csv={"mitigation": {}})
        self.assertLess(time.perf_counter() - started, 1)
        self.assertEqual(len(found), 1000)
        self.assertIn("did you mean", found[0])

    def test_a_missing_key_says_missing_and_a_blank_says_blank(self):
        columns = {"host": {"required": True}, "version": {"required": True}}
        _, found = self.read("a.jsonl", columns, '{"host": "pi-a", "version": ""}\n{"host": "pi-b", "version": null}\n'
                                                 '{"host": "pi-c"}\n')
        self.assertEqual(found, ["1: version: is required but blank", "2: version: is required but blank",
                                 "3: version: is required but missing"])

    def test_a_csv_row_with_fewer_cells_than_the_header_is_missing_them(self):
        _, found = self.read("a.csv", {"a": {}, "b": {"required": True}}, "a,b\nx\n")
        self.assertEqual(found, ["2: b: is required but missing"])

    def test_a_bad_json_line_does_not_hide_the_other_problems_of_its_file(self):
        _, found = self.read("a.jsonl", {"host": {"required": True}}, '{"host": ""}\n{not json}\n[1]\n{"host": ""}\n')
        self.assertEqual(found, ["1: host: is required but blank", "2: is not valid JSON: Expecting property name enclosed in "
                                 "double quotes", "3: is not a JSON object", "4: host: is required but blank"])

    def test_a_missing_column_is_one_problem_for_the_file_with_the_nearest_name(self):
        _, found = self.read("a.csv", {"cve": {}, "node": {}}, "cvee,node\nx,y\nx,y\n")
        self.assertEqual(found, ["0: column 'cve' is missing (did you mean 'cvee'?)"])

    def test_a_jsonl_column_no_row_has_is_one_problem_only_when_required(self):
        _, found = self.read("a.jsonl", {"host": {"required": True}, "note": {}}, '{"hosts": 1}\n{"hosts": 2}\n')
        self.assertEqual(found, ["0: column 'host' is missing (did you mean 'hosts'?)"])

    def test_lines_are_real_lines(self):
        _, found = self.read("a.csv", {"n": {"type": "integer"}}, 'n\n1\n\n"2\n3"\nx\n')
        self.assertEqual(found, ["4: n: '2\\n3' is not a whole number", "6: n: 'x' is not a whole number"])
        _, found = self.read("a.jsonl", {"n": {"type": "integer"}}, '{"n": 1}\n\n{"n": "x"}\n')
        self.assertEqual(found, ["3: n: 'x' is not a whole number"])

    def test_a_long_bad_value_is_shown_clipped(self):
        _, found = self.read("a.csv", {"n": {"type": "integer"}}, "n\n" + "x" * 200 + "\n")
        self.assertLess(len(found[0]), 80)

    def test_extra_fields_pass_through_unchanged(self):
        rows, _ = self.read("a.jsonl", {"n": {"type": "integer"}}, '{"n": 1, "other": [1]}\n')
        self.assertEqual(rows, [{"n": 1, "other": [1]}])


class ProblemsTests(Space):
    def test_a_file_without_columns_reads_as_today(self):
        self.jsonl("hosts.jsonl", {"host": 1})
        self.assertEqual(self.problems(hosts=None), [])
        sketch = load(self.play(hosts=None))
        self.assertEqual(sketch.sources["hosts"].config.get("columns"), None)

    def test_problems_name_the_real_file_and_line_and_field(self):
        self.jsonl("hosts.jsonl", {"host": "pi-a", "version": "1"}, {"host": "pi-b"})
        found = self.problems(hosts={"host": {"required": True}, "version": {"required": True}})
        self.assertEqual(found, ["hosts.jsonl line 2: version: is required but missing"])

    def test_several_files_fail_together_in_file_then_line_order(self):
        self.jsonl("hosts.jsonl", {"host": "pi-a"}, {"host": ""}, {"host": ""})
        self.file("costs.csv", "node,hours\npi-a,x\npi-b,2\npi-c,-1\n")
        found = self.problems(hosts={"host": {"required": True}}, costs_csv={"node": {}, "hours": {"type": "number", "min": 0}})
        self.assertEqual(found, ["hosts.jsonl line 2: host: is required but blank",
                                 "hosts.jsonl line 3: host: is required but blank",
                                 "costs.csv line 2: hours: 'x' is not a number",
                                 "costs.csv line 4: hours: -1 is below the minimum 0"])

    def test_in_names_the_file_and_column_and_the_nearest_valid_value(self):
        self.file("controls.csv", "node,mitigation\npi-a,firewall\npi-a,fierwall\n")
        self.file("mitigations.csv", "mitigation\nfirewall\nsegment\n")
        found = self.problems(controls_csv={"node": {}, "mitigation": {"in": "mitigations_csv.mitigation"}},
                              mitigations_csv={"mitigation": {}})
        self.assertEqual(found, ["controls.csv line 3: mitigation: 'fierwall' is not in mitigations.csv column mitigation "
                                 "(did you mean 'firewall'?)"])

    def test_a_long_list_of_allowed_values_is_capped(self):
        allowed = list("abcdefgh")
        self.file("a.csv", "v\nz\n")
        found = self.problems(a_csv={"v": {"values": allowed}})
        self.assertEqual(found, ["a.csv line 2: v: 'z' is not one of a, b, c, d, e and 3 more"])

    def test_a_file_that_is_not_readable_is_a_problem_not_a_crash(self):
        self.file("hosts.jsonl", "{not json}\n")
        self.assertEqual(self.problems(hosts={"host": {}}),
                         ["hosts.jsonl line 1: is not valid JSON: Expecting property name enclosed in double quotes"])

    def test_a_file_a_call_binds_is_not_read(self):
        self.jsonl("hosts.jsonl", {"host": ""})
        self.file("child.yaml", "name: child\nstage:\n  rows: { kind: file, columns: { host: { required: true } } }\n"
                  "  out: { kind: file, path: out.jsonl, access: write }\nscene:\n  initial: go\n  beats:\n"
                  "    go: { do: { write: out }, with: { from: rows }, to: done }\n    done: { final: true }\n")
        self.file("parent.yaml", "name: parent\nstage:\n  hosts: { kind: file, path: hosts.jsonl }\n"
                  "  out: { kind: file, path: out.jsonl, access: write }\nscene:\n  initial: call\n  beats:\n"
                  "    call: { do: { play: child.yaml }, with: { rows: hosts }, to: done }\n    done: { final: true }\n")
        self.assertEqual(validate.problems(load(self.dir / "parent.yaml")), [])


class CheckTests(Space):
    def declared(self, **spec) -> str:
        self.file("a.csv", "v\n")
        self.file("b.csv", "mitigation\n")
        return "\n".join(check(load(self.play(a_csv={"v": spec}, b_csv={"mitigation": {}}))))

    def test_it_refuses_an_unknown_key_with_the_nearest_one(self):
        self.assertIn("stage.a_csv.columns.v.requird: no such key (did you mean 'required'?)", self.declared(requird=True))

    def test_it_refuses_a_bad_type_with_the_nearest_one(self):
        self.assertIn("stage.a_csv.columns.v.type: 'numbr' is not a column type (did you mean 'number'?)", self.declared(type="numbr"))

    def test_it_refuses_min_on_a_column_that_is_not_a_number(self):
        self.assertIn("stage.a_csv.columns.v.min: limits a number or integer column, and this one is text", self.declared(min=0))

    def test_it_refuses_pattern_as_an_unknown_key(self):
        refused = self.declared(pattern="(a+)+$")
        self.assertIn("stage.a_csv.columns.v.pattern: no such key", refused)
        self.assertIn("the keys are type, required, unique, min, max, in, values, default", refused)

    def test_it_refuses_a_default_that_does_not_suit_the_column(self):
        self.assertIn("stage.a_csv.columns.v.default: does not suit the column: 'x' is not a number",
                      self.declared(type="number", default="x"))

    def test_it_refuses_an_in_naming_no_file_or_no_column(self):
        self.assertIn("stage.a_csv.columns.v.in: 'b_cv.mitigation' is not <file>.<column> of a file the play reads "
                      "(did you mean 'b_csv'?)", self.declared(**{"in": "b_cv.mitigation"}))
        self.assertIn("stage.a_csv.columns.v.in: 'b_csv' declares no column 'mitigaton' (did you mean 'mitigation'?)",
                      self.declared(**{"in": "b_csv.mitigaton"}))

    def test_it_refuses_a_name_map_sql_cannot_use(self):
        self.file("a.csv", "x y\n1\n")
        self.file("play.yaml", "name: t\nstage:\n  a: { kind: file, path: a.csv, columns: { x y: {} } }\n"
                  "  out: { kind: file, path: out.jsonl, access: write }\nscene:\n  initial: go\n  beats:\n"
                  "    go: { do: { write: out }, with: { from: rows }, to: done }\n    done: { final: true }\n"
                  "    rows: { do: { map: { action: sql } }, with: { from: [a], sql: 'SELECT 1 AS n', columns: { a: [\"q'r\"] } } }\n")
        found = "\n".join(check(load(self.dir / "play.yaml")))
        self.assertIn("scene.beats.rows.with.columns.a: column \"q'r\" is not a name a SELECT can use", found)
        self.assertIn("'a' declares column 'x y' is not a name a SELECT can use", found)

    def test_a_good_declaration_is_clean(self):
        self.assertEqual(self.declared(type="number", min=0, max=1, default=0.5, required=True, unique=True), "")


class RunTests(Space):
    def test_a_refused_run_prints_every_problem_from_two_files_exits_2_and_writes_nothing(self):
        self.jsonl("hosts.jsonl", {"host": ""})
        self.file("costs.csv", "node,hours\npi-a,x\n")
        play = self.play(hosts={"host": {"required": True}}, costs_csv={"hours": {"type": "number"}})
        out, err = io.StringIO(), io.StringIO()
        code = main(["run", str(play), "--out", str(self.dir / "runs")], stdout=out, stderr=err)
        self.assertEqual(code, 2)
        self.assertEqual(err.getvalue().splitlines(), ["understudy: hosts.jsonl line 1: host: is required but blank",
                                                       "understudy: costs.csv line 2: hours: 'x' is not a number"])
        self.assertFalse((self.dir / "runs").exists())

    def test_the_printed_list_is_the_first_20_problems_then_and_n_more(self):
        self.jsonl("hosts.jsonl", *[{"host": ""}] * 25)
        play = self.play(hosts={"host": {"required": True}})
        self.assertEqual(len(validate.problems(load(play))), 25)
        err = io.StringIO()
        code = main(["run", str(play), "--out", str(self.dir / "runs")], stdout=io.StringIO(), stderr=err)
        lines = err.getvalue().splitlines()
        self.assertEqual(code, 2)
        self.assertEqual(len(lines), 21)
        self.assertEqual(lines[19], "understudy: hosts.jsonl line 20: host: is required but blank")
        self.assertEqual(lines[20], "understudy: and 5 more")
        self.assertFalse((self.dir / "runs").exists())

    def test_a_stage_reads_the_typed_rows(self):
        self.file("a.csv", "n\n3\n")
        sketch = load(self.play(a_csv={"n": {"type": "integer"}}))
        sources = Sources(Capture.live(None), "run", print)
        self.assertEqual(asyncio.run(sources.read(sketch, "a_csv")), [{"n": 3}])
