import io

from src.play.cli import main
from tests.python.jev_double import JevDouble
from tests.python.test_farm_patches import FARM, FarmCase, fix, host

V31 = "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"
V30 = "CVSS:3.0/AV:L/AC:H/PR:L/UI:R/S:C/C:L/I:L/A:N"
V40 = "CVSS:4.0/AV:A/AC:L/AT:N/PR:N/UI:P/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"


def threat(cve, epss=None, kev=False, vector=V31, as_of="2026-12-26"):
    return {"cve": cve, "epss": epss, "known_exploited": kev, "cvss_vector": vector, "as_of": as_of}


class ThreatTests(FarmCase):
    def patch(self, threats, **props):
        """The one patch as the `due` beat gives it: the beats after it (impact, cost, score) are not under test here."""
        (found,) = self.play([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], threats, pieces=("due",), **props)["due"]
        return found

    def test_a_patch_carries_its_cves_epss_known_exploited_flag_and_vector(self):
        found = self.patch([threat("CVE-2099-0001", 0.2, True)])
        self.assertEqual((found["worst_cve"], found["epss"], found["known_exploited"], found["cvss_vector"]),
                         ("CVE-2099-0001", 0.2, True, V31))

    def test_the_worst_cve_has_the_highest_epss_and_urgency_is_read_nowhere(self):
        advisories = [{**fix("CVE-2099-0001", "2.0-1"), "urgency": "high"}, {**fix("CVE-2099-0002", "2.0-1"), "urgency": "low"}]
        (found,) = self.play([host("pi-a", "1.0-1")], advisories, [threat("CVE-2099-0001", 0.01), threat("CVE-2099-0002", 0.4)],
                             pieces=("due",))["due"]
        self.assertEqual((found["worst_cve"], found["epss"]), ("CVE-2099-0002", 0.4))

    def test_a_known_exploited_cve_has_at_least_the_kev_floor_whatever_its_epss(self):
        def freqs(**props):
            out = self.play([host("pi-a", "1.0-1"), host("pi-a", "1.0-1", source="curl")],
                            [fix("CVE-2099-0001", "2.0-1"), fix("CVE-2099-0002", "2.0-1", source="curl")],
                            [threat("CVE-2099-0001", 0.01, True), threat("CVE-2099-0002", 0.9, True)], pieces=("due",), **props)
            return {row["worst_cve"]: row["freq"] for row in out["due"]}
        self.assertEqual(freqs(), {"CVE-2099-0001": 0.5, "CVE-2099-0002": 0.9})
        self.assertEqual(freqs(kev_floor=0.8)["CVE-2099-0001"], 0.8)

    def test_a_longer_window_raises_the_frequency(self):
        self.assertEqual(self.patch([threat("CVE-2099-0001", 0.5)], window_days=60)["freq"], 0.75)

    def test_a_cve_with_no_threat_row_is_scored_unknown_has_no_epss_or_vector_and_is_named_in_the_notes(self):
        out = self.play([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], [], pieces=("due", "notes_file"), unknown_epss=0.001)
        (found,) = out["due"]
        self.assertEqual((found["freq"], found["epss"], found["cvss_vector"]), (0.001, None, None))
        (note,) = out["notes_file"]
        self.assertEqual(note["about"], "CVE-2099-0001")
        self.assertIn("0.001", note["note"])

    def test_a_threat_file_older_than_stale_days_gets_one_note_naming_its_oldest_date(self):
        # the fresh side and the exact boundary are in test_farm_sample (FormulaEdgeTests)
        stale = self.play([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], [threat("CVE-2099-0001", 0.1, as_of="2026-12-10")],
                          pieces=("notes_file",))
        (note,) = stale["notes_file"]
        self.assertEqual(note["about"], "threats")
        self.assertIn("2026-12-10", note["note"])

    def test_one_good_vector_of_each_version_is_accepted(self):
        sources = {"CVE-2099-0001": V30, "CVE-2099-0002": V31, "CVE-2099-0003": V40}
        out = self.play([host("pi-a", "1.0-1", source=f"p{n}") for n in (1, 2, 3)],
                        [fix(cve, "2.0-1", source=f"p{n}") for n, cve in enumerate(sources, 1)],
                        [threat(cve, 0.1, vector=vector) for cve, vector in sources.items()], pieces=("due",))
        self.assertEqual({row["worst_cve"]: row["cvss_vector"] for row in out["due"]}, sources)

    def test_a_malformed_vector_fails_the_run_naming_the_cve_and_the_value(self):
        err = io.StringIO()
        bad = threat("CVE-2099-0001", 0.1, vector="CVSS:3.1/AV:N")
        files = self.files([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], [bad])
        argv = ["run", str(FARM / "farm.yaml"), "--out", str(self.dir / "runs"), "--with", "today=2026-12-27",
                *(arg for name, path in files.items() for arg in ("--with", f"{name}={path}"))]
        self.assertEqual(main(argv, make_jev=JevDouble, stdout=io.StringIO(), stderr=err), 1)
        self.assertIn("CVE-2099-0001", err.getvalue())
        self.assertIn("CVSS:3.1/AV:N", err.getvalue())

    def test_a_bad_epss_is_refused_with_the_other_input_errors_before_the_run(self):
        err = io.StringIO()
        files = self.files([{"host": "pi-a", "package": "x", "version": "1"}], [fix("CVE-2099-0001", "2.0-1")],
                           [threat("CVE-2099-0001", 1.5)])
        argv = ["run", str(FARM / "farm.yaml"), "--out", str(self.dir / "runs"),
                *(arg for name, path in files.items() for arg in ("--with", f"{name}={path}"))]
        self.assertEqual(main(argv, stdout=io.StringIO(), stderr=err), 2)
        lines = err.getvalue().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertIn("hosts.jsonl", lines[0])
        self.assertIn("threats.jsonl line 1: epss", lines[1])

    def test_a_bad_today_is_refused_before_the_run_in_one_line_and_an_unknown_with_name_is_refused(self):
        files = self.files([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")])
        base = ["run", str(FARM / "farm.yaml"), "--out", str(self.dir / "runs"),
                *(arg for name, path in files.items() for arg in ("--with", f"{name}={path}"))]
        for bad in ("27-12-2026", "2026-13-45", "tomorrow"):
            err = io.StringIO()
            self.assertEqual(main([*base, "--with", f"today={bad}"], make_jev=JevDouble, stdout=io.StringIO(), stderr=err), 2)
            self.assertEqual(err.getvalue(), f"understudy: today must be a date like 2026-12-27 (YYYY-MM-DD), not '{bad}'\n")
        self.assertEqual(main([*base, "--with", "nosuch=1"], stdout=io.StringIO(), stderr=io.StringIO()), 2)

    def test_a_blank_today_still_means_the_day_the_run_starts(self):
        out = self.play([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], pieces=("due",), today="")
        self.assertEqual(len(out["due"]), 1)
