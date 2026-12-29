import io
import json
import tempfile
import unittest
from pathlib import Path

from src.play.check import check
from src.play.cli import main
from src.play.loader import load, read_template
from src.play.plan import plan


class SayCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def play(self, rows=({"total_risk": 12.5, "ready": True, "oldest": "2026-12-20", "nothing": None},), say="totals"):
        (self.dir / "totals.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        path = self.dir / "play.yaml"
        path.write_text("name: tiny\nstage:\n  totals: { kind: file, path: totals.jsonl }\n"
                        "  out: { kind: file, path: out.jsonl, access: write }\nscene:\n  initial: go\n  beats:\n"
                        "    go: { do: { write: out }, with: { from: totals }, to: tell }\n"
                        f"    tell: {{ do: {{ say: {say} }}, to: done }}\n    done: {{ final: true }}\n", encoding="utf-8")
        return path

    def run_it(self, path):
        out, err = io.StringIO(), io.StringIO()
        code = main(["run", str(path), "--out", str(self.dir / "runs")], stdout=out, stderr=err)
        return code, out.getvalue().splitlines(), err.getvalue()


class SayTests(SayCase):
    def test_each_field_is_a_line_with_underscores_as_spaces_before_wrote(self):
        code, lines, _ = self.run_it(self.play())
        self.assertEqual(code, 0)
        said = ["total risk: 12.5", "ready: true", "oldest: 2026-12-20", "nothing: "]
        start = lines.index(said[0])
        self.assertEqual(lines[start:start + 4], said)
        self.assertTrue(lines[start + 4].startswith("wrote "))

    def test_the_lines_are_kept_in_summary_json(self):
        self.run_it(self.play())
        summary = json.loads(next((self.dir / "runs").glob("run-*/summary.json")).read_text(encoding="utf-8"))
        self.assertEqual(summary["say"], ["total risk: 12.5", "ready: true", "oldest: 2026-12-20", "nothing: "])

    def test_a_piece_with_two_rows_fails_the_run_naming_the_piece(self):
        code, _, err = self.run_it(self.play(rows=({"a": 1}, {"a": 2})))
        self.assertEqual(code, 1)
        self.assertIn("say totals: the piece has 2 rows; it needs exactly one", err)
        self.assertFalse(list((self.dir / "runs").glob("run-*/out.jsonl")))


class SayCheckTests(SayCase):
    def test_the_plan_shows_a_say_as_a_beat_reading_its_piece(self):
        found = plan(read_template(self.play())[0])
        beat = next(each for each in found["nodes"] if each["id"] == "tell")
        self.assertEqual(beat["action"], "say:totals")
        self.assertIn({"from": "totals", "to": "tell", "kind": "reads"}, found["edges"])

    def test_an_unknown_piece_is_refused_with_the_nearest_name(self):
        found = "\n".join(check(load(self.play(say="totls"))))
        self.assertIn("scene.beats.tell.do.say: 'totls' is not a piece (did you mean 'totals'?)", found)

    def test_a_known_piece_passes(self):
        self.assertEqual(check(load(self.play())), [])
