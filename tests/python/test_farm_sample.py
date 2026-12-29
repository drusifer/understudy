import csv
import io
import json
import tempfile
import unittest
from pathlib import Path

from src.jev import Chosen
from src.play.cli import main
from src.play.sources.capture import CaptureStore
from tests.python.jev_double import JevDouble
from tests.python.test_farm_patches import FARM, FarmCase, fix, host
from tests.python.test_farm_threats import threat

SAMPLE = FARM / "sample"
EXPECTED = Path(__file__).resolve().parents[1] / "fixtures" / "farm"
PLAY = FARM / "farm.yaml"
LONG = "initial-access > execution > privilege-escalation"


def pick(chain):
    return lambda state, instructions, options: Chosen(chain, 0.9, {name: 0.9 if name == chain else 0.1 for name in options})


class SampleCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def run_sample(self, *extra, jev=None):
        """The shipped play, on its shipped sample unless `extra` names other files, through the command line."""
        out, err = io.StringIO(), io.StringIO()
        code = main(["run", str(PLAY), "--out", str(self.dir / "runs"), "--with", "today=2026-12-27", *extra],
                    make_jev=lambda: jev, store=CaptureStore(self.dir / "cache"), stdout=out, stderr=err)
        return code, out.getvalue(), err.getvalue()

    def written(self, name):
        (path,) = (self.dir / "runs").rglob(name)
        return path.read_text(encoding="utf-8")


class EndToEndTests(SampleCase):
    def test_the_sample_run_gives_the_hand_computed_report_row_by_row(self):
        jev = JevDouble(choose_fn=pick(LONG))
        code, said, err = self.run_sample(jev=jev)
        self.assertEqual((code, err), (0, ""))
        expected = list(csv.DictReader(io.StringIO((EXPECTED / "report.csv").read_text(encoding="utf-8"))))
        got = list(csv.DictReader(io.StringIO(self.written("report.csv"))))
        self.assertEqual(len(got), len(expected))
        for want, have in zip(expected, got, strict=True):
            self.assertEqual(have, want)
        self.assertEqual(self.written("notes.txt").splitlines()[2:], (EXPECTED / "notes.txt").read_text(encoding="utf-8").splitlines())
        self.assertEqual([json.loads(line)["node"] for line in self.written("unpatchable.jsonl").splitlines()], ["pi-a", "pi-b"])
        self.assertIn("result: 3 patches ranked", said)
        self.assertIn("chains placed by Jev: 1 (see notes.txt)", said)
        self.assertEqual(len(jev.requests), 1)

    def test_a_run_refused_for_problems_in_several_files_prints_every_one_and_starts_nothing(self):
        (self.dir / "hosts.jsonl").write_text('{"host": "pi-a", "package": "curl", "source": "curl"}\n', encoding="utf-8")
        (self.dir / "advisories.jsonl").write_text(
            '{"cve": "CVE-2099-0001", "source": "curl", "status": "pending"}\n', encoding="utf-8")
        (self.dir / "threats.jsonl").write_text('{"cve": "CVE-2099-0001", "epss": 2}\n', encoding="utf-8")
        (self.dir / "controls.csv").write_text("node,mitigation,maturity\npi-a,M9999,0.5\n", encoding="utf-8")
        given = [f"{path.stem}={path}" for path in sorted(self.dir.iterdir())]
        code, _, err = self.run_sample(*(arg for each in given for arg in ("--with", each)))
        self.assertEqual(code, 2)
        lines = err.splitlines()
        self.assertTrue(all(line.startswith("understudy:") for line in lines))
        for name in ("hosts.jsonl", "advisories.jsonl", "threats.jsonl", "controls.csv"):
            self.assertTrue(any(name in line for line in lines), name)
        self.assertFalse((self.dir / "runs").exists())

    def test_a_run_with_nothing_to_patch_writes_a_header_only_report_and_says_so(self):
        (self.dir / "hosts.jsonl").write_text(
            "".join(json.dumps(host(node, "9.0-1", "openssl")) + "\n" for node in ("pi-a", "pi-b")), encoding="utf-8")
        code, said, _ = self.run_sample("--with", f"hosts={self.dir / 'hosts.jsonl'}", jev=JevDouble())
        self.assertEqual(code, 0)
        self.assertEqual(len(self.written("report.csv").splitlines()), 1)
        self.assertIn("result: nothing to patch", said)


class FormulaEdgeTests(FarmCase):
    def freq(self, epss, **props):
        (found,) = self.patches([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], [threat("CVE-2099-0001", epss)], **props)
        return found["freq"]

    def notes(self, as_of):
        out = self.play([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], [threat("CVE-2099-0001", 0.1, as_of=as_of)],
                        pieces=("notes_file",))
        return [n["about"] for n in out["notes_file"]]

    def test_the_threat_file_is_stale_only_past_stale_days_exactly(self):
        self.assertEqual(self.notes("2026-12-20"), [])  # today 2026-12-27, stale_days 7: exactly on the boundary
        self.assertEqual(self.notes("2026-12-19"), ["threats"])

    def test_the_frequency_at_a_30_day_window_is_the_epss_itself_at_both_ends(self):
        self.assertEqual((self.freq(0, window_days=30), self.freq(1, window_days=30)), (0, 1))

    def test_a_choice_for_a_cve_with_no_threat_row_is_used_and_scored_at_the_unknown_frequency(self):
        out = self.play([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], [],
                        {"choices": [{"cve": "CVE-2099-0001", "chain": "initial-access > execution"}]}, pieces=("likelihood_file",))
        self.assertEqual([(r["chain"], r["how"], r["likelihood"]) for r in out["likelihood_file"]],
                         [("initial-access > execution", "owner", 0.0001)])
