import asyncio
import csv
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

from src.paths import ROOT
from src.play.check import check
from src.play.cli import main
from src.play.fragment import Fragment
from src.play.loader import load
from src.play.registry import library
from src.play.run import run_sketch
from src.play.sources.capture import CaptureStore
from src.play.sources.reader import Capture
from tests.python.jev_double import JevDouble

FARM = ROOT / "examples" / "farm"
PIECES = {"patches_file": "scored", "notes_file": "notes", "likelihood_file": "likelihood", "candidates_file": "candidates",
          "unpatchable_file": "unpatchable", "report_file": "report"}  # the old output names, each now the piece it was written from

def host(node, version, source="openssl"):
    return {"host": node, "package": source, "source": source, "version": version}


def fix(cve, fixed, source="openssl", status="resolved"):
    return {"cve": cve, "source": source, "status": status, "fixed": fixed}


class FarmCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def files(self, hosts, advisories, threats=(), tables=None) -> dict[str, Path]:
        """The three script files as JSONL, and each owner CSV in `tables` (name to rows); a node with no controls is named
        in the notes, so unless the test gives `controls` every host starts with one control at maturity 0."""
        for name, rows in (("hosts", hosts), ("advisories", advisories), ("threats", threats)):
            (self.dir / f"{name}.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        found = {name: self.dir / f"{name}.jsonl" for name in ("hosts", "advisories", "threats")}
        known = (tables or {}).get("mitigations", [{"mitigation": "M1050"}])[0]["mitigation"]
        controls = [{"node": h["host"], "mitigation": known, "maturity": 0} for h in hosts]
        nodes = sorted({h["host"] for h in hosts})
        workloads = [{"workload": f"w-{n}", "node": n, "loss": 1000, "replicas": 0} for n in nodes]
        costs = [{"node": "default", "downtime_per_hour": 0, "patch_hours": 0.5, "reboot_cost": 0}]
        for name, rows in {"controls": controls, "workloads": workloads, "costs": costs, **(tables or {})}.items():
            path = found[name] = self.dir / f"{name}.csv"
            with path.open("w", encoding="utf-8", newline="") as out:
                header = {"workloads": ["workload", "node", "loss", "replicas"],
                          "costs": ["node", "downtime_per_hour", "patch_hours", "reboot_cost"],
                          "reboot_packages": ["source"]}.get(name, ["node", "mitigation", "maturity"])
                writer = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else header)
                writer.writeheader()
                writer.writerows(rows)
        return found

    def play(self, hosts, advisories, threats=(), tables=None, jev=None, stubs=None, pieces=tuple(PIECES), **props):
        """The run's outputs as rows, by output name (only the `pieces` asked for are computed); `today` is always given so a
        run does not depend on the calendar. `jev` is the double a CVE the rules leave open is asked of (one that picks the
        first chain offered, if none is given). `stubs` (beat name to rows) stand in for beats a test does not exercise."""
        sketch = load(FARM / "farm.yaml", self.files(hosts, advisories, threats, tables), {"today": "2026-12-27", **props})

        async def read():
            with Fragment(sketch, jev=jev or JevDouble(), stubs=stubs) as session:
                return {key: await session.read(PIECES.get(key, key)) for key in pieces}  # a name not in PIECES is a beat's

        return asyncio.run(read())

    def report(self, hosts, advisories, threats=(), tables=None, jev=None, **props) -> dict[str, str]:
        """A whole run: the text of each file it wrote, by file name."""
        sketch = load(FARM / "farm.yaml", self.files(hosts, advisories, threats, tables), {"today": "2026-12-27", **props})
        capture = Capture.live(CaptureStore(self.dir / "cache"), jev or JevDouble())
        result = asyncio.run(run_sketch(sketch, self.dir / "runs", library(), lambda _: None, capture))
        self.result = result
        return {path.name: path.read_text(encoding="utf-8") for path in result.outputs.values()}

    def patches(self, hosts, advisories, threats=(), **props) -> list[dict]:
        """The patches as the `due` beat lists them (installed and fixed are named from and to, as in the report)."""
        due = self.play(hosts, advisories, threats, pieces=("due",), **props)["due"]
        return [{**{k: v for k, v in row.items() if k not in ("installed", "fixed")}, "from": row["installed"], "to": row["fixed"]}
                for row in due]


class PatchTests(FarmCase):
    def test_the_play_is_clean_and_lists_its_patches_for_the_sample(self):
        self.assertEqual(check(load(FARM / "farm.yaml")), [])
        sketch = load(FARM / "farm.yaml")

        async def read():
            with Fragment(sketch, jev=JevDouble()) as session:
                return await session.read("scored")

        found = asyncio.run(read())
        self.assertEqual([(p["node"], p["source"]) for p in found], [("pi-a", "curl"), ("pi-a", "openssl"), ("pi-b", "openssl")])

    def test_a_patch_goes_from_the_installed_to_the_highest_fix_and_names_its_cves(self):
        found = self.patches([host("pi-a", "3.5.4-1")], [fix("CVE-2099-0002", "3.5.6-1"), fix("CVE-2099-0001", "3.5.5-1")])
        self.assertEqual([{k: p[k] for k in ("node", "source", "from", "to", "cves_fixed")} for p in found],
                         [{"node": "pi-a", "source": "openssl", "from": "3.5.4-1", "to": "3.5.6-1",
                           "cves_fixed": "CVE-2099-0001; CVE-2099-0002"}])

    def test_two_nodes_with_one_package_get_two_patches_each_from_its_own_version(self):
        found = self.patches([host("pi-a", "1.0-1"), host("pi-b", "1.1-1")], [fix("CVE-2099-0001", "1.2-1")])
        self.assertEqual([(p["node"], p["from"]) for p in found], [("pi-a", "1.0-1"), ("pi-b", "1.1-1")])

    def test_a_package_at_or_above_every_fix_has_no_patch(self):
        self.assertEqual(self.patches([host("pi-a", "1.2-1"), host("pi-b", "1.3-1")], [fix("CVE-2099-0001", "1.2-1")]), [])

    def test_a_cve_the_installed_version_already_has_is_not_listed(self):
        found = self.patches([host("pi-a", "1.1-1")], [fix("CVE-2099-0001", "1.0-1"), fix("CVE-2099-0002", "1.2-1")])
        self.assertEqual([p["cves_fixed"] for p in found], ["CVE-2099-0002"])

    def test_a_tilde_sorts_below_the_release(self):
        self.assertEqual(len(self.patches([host("pi-a", "1.0~rc1-1")], [fix("CVE-2099-0001", "1.0-1")])), 1)
        self.assertEqual(self.patches([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "1.0~rc1-1")]), [])

    def test_an_epoch_outranks_everything(self):
        self.assertEqual(len(self.patches([host("pi-a", "9.9-1")], [fix("CVE-2099-0001", "1:1.0-1")])), 1)
        self.assertEqual(self.patches([host("pi-a", "1:1.0-1")], [fix("CVE-2099-0001", "9.9-1")]), [])

    def test_an_open_advisory_gives_no_patch(self):
        self.assertEqual(self.patches([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", None, status="open")]), [])

    def test_an_advisory_for_a_package_no_node_has_is_ignored(self):
        self.assertEqual(self.patches([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1", source="nosuchpkg")]), [])

    def test_a_package_on_many_binary_lines_is_one_patch(self):
        found = self.patches([host("pi-a", "1.0-1"), {**host("pi-a", "1.0-1"), "package": "libssl3"}], [fix("CVE-2099-0001", "2.0-1")])
        self.assertEqual(len(found), 1)


class RefusalTests(FarmCase):
    def test_a_host_line_missing_its_source_or_version_is_refused_with_every_other_input_error(self):
        no_source = {"host": "pi-b", "package": "x", "version": "1"}
        no_version = {"host": "pi-c", "package": "y", "source": "y"}
        files = self.files([host("pi-a", "1.0-1"), no_source, no_version],
                           [{"cve": "CVE-2099-0001", "source": "openssl", "status": "later", "fixed": None}])
        err = io.StringIO()
        argv = ["run", str(FARM / "farm.yaml"), "--out", str(self.dir / "runs"),
                "--with", f"hosts={files['hosts']}", "--with", f"advisories={files['advisories']}"]
        self.assertEqual(main(argv, stdout=io.StringIO(), stderr=err), 2)
        self.assertEqual(err.getvalue().splitlines(), [
            "understudy: hosts.jsonl line 2: source: is required but missing",
            "understudy: hosts.jsonl line 3: version: is required but missing",
            "understudy: advisories.jsonl line 1: status: 'later' is not one of open, resolved"])
        self.assertFalse((self.dir / "runs").exists())


class AdvisoriesScriptTests(unittest.TestCase):
    def test_it_writes_no_urgency(self):
        spec = importlib.util.spec_from_file_location("farm_advisories", FARM / "advisories.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        release = {"status": "resolved", "fixed_version": "2-1", "urgency": "high"}
        tracker = {"openssl": {"CVE-2099-0001": {"description": "invented", "releases": {"trixie": release}}}}
        (row,) = module.advisories(tracker, "trixie", {"openssl"})
        self.assertEqual(row, {"cve": "CVE-2099-0001", "source": "openssl", "status": "resolved", "fixed": "2-1",
                               "summary": "invented"})
        self.assertNotIn('"urgency"', module.__doc__)
