from src.play.loader import load
from tests.python.jev_double import JevDouble
from tests.python.test_farm_chains import MITIGATIONS, rule
from tests.python.test_farm_patches import FARM, FarmCase, fix, host
from tests.python.test_farm_scoring import cost
from tests.python.test_farm_threats import threat as full_threat


def threat(cve, epss):
    """A threat row with no CVSS vector (so no chain to place) read on 2026-12-20."""
    return full_threat(cve, epss, vector=None, as_of="2026-12-20")

FIELDS = ("rank,node,source,from,to,cves_fixed,worst_cve,epss,known_exploited,chain,workloads_exposed,risk_removed,patch_cost,"
          "score,cumulative_risk_removed,break_even")
NODES = [host("pi-a", "1.0-1"), host("pi-b", "1.0-1"), host("pi-c", "1.0-1")]
FIRST = [fix("CVE-2099-0001", "2.0-1")]
# each node loses 1000 and the patch removes 200 of it (EPSS 0.2); pi-b's downtime costs 500, so its score is below zero
COSTS = [cost("default", 0, 0.5, 0), cost("pi-b", 1000, 0.5, 0)]


class ReportCase(FarmCase):
    @classmethod
    def setUpClass(cls):
        """The default case is run once (a whole run, and the pieces) for every test that only reads its result."""
        super().setUpClass()
        probe = cls("setUp")
        probe.setUp()
        cls.addClassCleanup(probe.doCleanups)
        cls.default_files = probe.run_report()
        cls.default_result = probe.result
        cls.default_rows = probe.rows()

    def tables(self, tables):
        return {"mitigations": MITIGATIONS, "costs": COSTS, **(tables or {})}

    def run_report(self, hosts=NODES, advisories=FIRST, threats=None, tables=None, **props):
        threats = [threat("CVE-2099-0001", 0.2)] if threats is None else threats
        return self.report(hosts, advisories, threats, self.tables(tables), JevDouble(), **props)

    def rows(self, hosts=NODES, advisories=FIRST, threats=None, tables=None, **props):
        threats = [threat("CVE-2099-0001", 0.2)] if threats is None else threats
        return self.play(hosts, advisories, threats, self.tables(tables), JevDouble(), pieces=("report_file",), **props)["report_file"]


class FormatTests(ReportCase):
    def test_the_outputs_declare_their_formats_and_columns_on_the_stage(self):
        sinks = load(FARM / "farm.yaml").sinks
        self.assertEqual({s.file: s.format for s in sinks.values()},
                         {"report.csv": "csv", "report.txt": "text", "notes.txt": "text", "unpatchable.jsonl": "jsonl"})
        self.assertEqual(",".join(sinks["report_file"].columns), FIELDS)
        self.assertEqual(sinks["report_text"].columns, sinks["report_file"].columns)
        self.assertEqual(sinks["notes_file"].columns, ("about", "note"))


class RankTests(ReportCase):
    def test_rows_are_ranked_by_score_then_node_with_both_signs_a_running_total_and_break_even(self):
        files = self.default_files
        self.assertEqual(files["report.csv"].splitlines(), [
            FIELDS,
            "1,pi-a,openssl,1.0-1,2.0-1,CVE-2099-0001,CVE-2099-0001,0.2,false,,w-pi-a,200.00,0.00,200.00,200.00,true",
            "2,pi-c,openssl,1.0-1,2.0-1,CVE-2099-0001,CVE-2099-0001,0.2,false,,w-pi-c,200.00,0.00,200.00,400.00,true",
            "3,pi-b,openssl,1.0-1,2.0-1,CVE-2099-0001,CVE-2099-0001,0.2,false,,w-pi-b,200.00,500.00,-300.00,600.00,false"])

    def test_the_text_report_is_the_same_rows_as_an_aligned_table(self):
        lines = self.default_files["report.txt"].splitlines()
        self.assertEqual(lines[0].split(), FIELDS.split(","))
        self.assertEqual(set(lines[1].replace(" ", "")), {"-"})
        self.assertEqual([line.split()[:3] for line in lines[2:]],
                         [["1", "pi-a", "openssl"], ["2", "pi-c", "openssl"], ["3", "pi-b", "openssl"]])
        self.assertTrue(all(line == line.rstrip() for line in lines))

    def test_the_worst_cve_has_the_highest_epss_and_its_epss_and_chain_are_shown(self):
        tables = {"chain_rules": [rule("x > y", vector="network"), rule("p > q", vector="local")],
                  "choices": [{"cve": "CVE-2099-0001", "chain": "x > y"}, {"cve": "CVE-2099-0002", "chain": "p > q"}]}
        (row,) = self.rows(NODES[:1], [*FIRST, fix("CVE-2099-0002", "2.0-1")],
                           [threat("CVE-2099-0001", 0.2), threat("CVE-2099-0002", 0.4)], tables)
        self.assertEqual((row["worst_cve"], row["epss"], row["chain"], row["cves_fixed"]),
                         ("CVE-2099-0002", "0.4", "p > q", "CVE-2099-0001; CVE-2099-0002"))

    def test_a_cve_with_no_epss_shows_the_value_it_was_scored_at_not_a_blank(self):
        (row,) = self.rows(NODES[:1], threats=[threat("CVE-2099-0001", None)], unknown_epss=0.001)
        self.assertEqual(row["epss"], "unknown (scored at 0.001)")

    def test_money_columns_always_have_two_decimal_places(self):
        rows = self.rows(tables={"costs": [cost("default", 0, 0.5, 0), cost("pi-b", 1964.25, 1, 0)]})
        self.assertEqual([r["patch_cost"] for r in rows], ["0.00", "0.00", "1964.25"])
        self.assertEqual([r["cumulative_risk_removed"] for r in rows], ["200.00", "400.00", "600.00"])

    def test_on_equal_epss_the_known_exploited_cve_is_the_worst(self):
        (row,) = self.rows(NODES[:1], [*FIRST, fix("CVE-2099-0002", "2.0-1")],
                           [threat("CVE-2099-0001", 0.3), {**threat("CVE-2099-0002", 0.3), "known_exploited": True}])
        self.assertEqual((row["worst_cve"], row["known_exploited"]), ("CVE-2099-0002", True))

    def test_the_cumulative_column_ends_at_the_total_risk_removed_and_break_even_is_score_above_zero(self):
        rows = self.default_rows
        self.assertEqual([(r["rank"], r["break_even"]) for r in rows], [(1, True), (2, True), (3, False)])
        self.assertEqual(float(rows[-1]["cumulative_risk_removed"]), sum(float(r["risk_removed"]) for r in rows))


class RunTests(ReportCase):
    def test_a_run_writes_exactly_the_four_declared_files_and_says_its_summary(self):
        files = self.default_files
        self.assertEqual(sorted(files), ["notes.txt", "report.csv", "report.txt", "unpatchable.jsonl"])
        self.assertEqual(files["notes.txt"].splitlines()[:2], ["about  note", "-----  ----"])
        self.assertEqual(self.default_result.outcome, "patches_ranked")
        said = self.default_result.summary["say"]
        self.assertEqual(said[:3], ["result: 3 patches ranked", "worth patching (score above zero): 2 (ranks 1 to 2)",
                                    "total risk removed: 600.00"])
        self.assertEqual(said[3:7], ["no fix yet: 0 (see unpatchable.jsonl)", "chains placed by Jev: 0 (see notes.txt)",
                                     "notes: 0 (see notes.txt)", "oldest threat data: 2026-12-20"])
        self.assertTrue(said[7].startswith("limit: costs are per patch, as if each were applied alone"))
        self.assertIn("a node once per patch", said[7])

    def test_the_limit_is_two_short_sentences(self):
        limit = self.default_result.summary["say"][-1]
        sentences = [part for part in limit.split(". ") if part]
        self.assertEqual(len(sentences), 2)
        self.assertLess(max(map(len, sentences)), 140)
        self.assertNotIn("a little less risk than it shows", limit)

    def test_nothing_to_patch_writes_the_header_only_and_ends_with_that_outcome_and_no_fix_yet_counts_each_cve_once(self):
        files = self.run_report(advisories=[fix("CVE-2099-0001", "0.5-1"), {**fix("CVE-2099-0002", None), "status": "open"}])
        self.assertEqual(files["report.csv"], FIELDS + "\n")
        self.assertEqual(len(files["report.txt"].splitlines()), 2)
        self.assertEqual(self.result.outcome, "nothing_to_patch")
        self.assertEqual(self.result.summary["say"][:2], ["result: nothing to patch", "worth patching (score above zero): 0"])
        self.assertIn("no fix yet: 1 (see unpatchable.jsonl)", self.result.summary["say"])  # three nodes have it, one CVE

    def test_two_runs_on_the_same_files_write_the_same_four_files_byte_for_byte(self):
        self.assertEqual(self.default_files, self.run_report())

    def test_a_failed_run_publishes_no_report(self):
        bad = {**threat("CVE-2099-0001", 0.2), "cvss_vector": "not a vector"}
        with self.assertRaisesRegex(Exception, "CVSS vector"):
            self.run_report(threats=[bad])
        self.assertEqual([p.name for p in (self.dir / "runs").rglob("report.*")], [])
