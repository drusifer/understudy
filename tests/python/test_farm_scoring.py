import io

from src.play.cli import main
from tests.python.jev_double import JevDouble
from tests.python.test_farm_chains import MITIGATIONS, NETWORK, control
from tests.python.test_farm_patches import FARM, FarmCase, fix, host
from tests.python.test_farm_threats import threat


def work(workload, loss, replicas, node="pi-a"):
    return {"workload": workload, "node": node, "loss": loss, "replicas": replicas}


def cost(node, per_hour, hours, reboot):
    return {"node": node, "downtime_per_hour": per_hour, "patch_hours": hours, "reboot_cost": reboot}


# ARCH section 6 worked example: impact 4000, a half-strength control on initial access, 100 an hour for half an hour
PAIR = [work("web", 1000, 1), work("db", 3000, 0)]
COST = [cost("pi-a", 100, 0.5, 0)]
FIRST = [fix("CVE-2099-0001", "2.0-1")]


class ScoreCase(FarmCase):
    def run_farm(self, workloads=PAIR, costs=COST, advisories=FIRST, threats=None, hosts=None, tables=None, **props):
        threats = [threat("CVE-2099-0001", 0.2)] if threats is None else threats
        tables = {"mitigations": MITIGATIONS, "chain_rules": [NETWORK], "controls": [control("M1", 0.5)],
                  "workloads": workloads, "costs": costs, **(tables or {})}
        return self.play(hosts or [host("pi-a", "1.0-1")], advisories, threats, tables, JevDouble(),
                         pieces=("patches_file", "notes_file"), **props)

    def by_node(self, **kwargs):
        """One run over several nodes (each case its own node), the patch of each by node name."""
        return {p["node"]: p for p in self.run_farm(**kwargs)["patches_file"]}

    def scored(self, **kwargs):
        (found,) = self.run_farm(**kwargs)["patches_file"]
        return found

    def refused(self, tables):
        err = io.StringIO()
        files = self.files([host("pi-a", "1.0-1")], FIRST, [threat("CVE-2099-0001", 0.2)], tables)
        argv = ["run", str(FARM / "farm.yaml"), "--out", str(self.dir / "runs"), "--with", "today=2026-12-27",
                *(arg for name, path in files.items() for arg in ("--with", f"{name}={path}"))]
        self.assertEqual(main(argv, make_jev=JevDouble, stdout=io.StringIO(), stderr=err), 2)
        return err.getvalue()


class RiskTests(ScoreCase):
    def test_impact_is_the_sum_of_loss_and_risk_removed_is_the_chance_times_it_and_the_worked_example_scores_356_25(self):
        found = self.scored()
        self.assertEqual((found["impact"], found["risk_removed"]), (4000, 400.0))
        self.assertEqual((found["downtime"], found["patch_cost"], found["score"]), (43.75, 43.75, 356.25))

    def test_two_cves_on_one_patch_combine_and_never_exceed_the_impact(self):
        both = [*PAIR, *[{**w, "node": "pi-b"} for w in PAIR]]  # pi-a has the half-strength control, pi-b has none
        found = self.by_node(workloads=both, hosts=[host("pi-a", "1.0-1"), host("pi-b", "1.0-1", source="curl")],
                             advisories=[*FIRST, fix("CVE-2099-0002", "2.0-1"), fix("CVE-2099-0003", "2.0-1", source="curl"),
                                         fix("CVE-2099-0004", "2.0-1", source="curl")],
                             threats=[threat("CVE-2099-0001", 0.2), threat("CVE-2099-0002", 0.12),
                                      threat("CVE-2099-0003", 1), threat("CVE-2099-0004", 1)],
                             tables={"controls": [control("M1", 0.5), control("M1", 0, node="pi-b")]})
        self.assertEqual((found["pi-a"]["risk_removed"], found["pi-b"]["risk_removed"]), (616.0, 4000.0))

    def test_a_node_with_no_workloads_has_impact_and_risk_zero_and_is_named_in_the_notes(self):
        out = self.run_farm(workloads=[])
        (found,) = out["patches_file"]
        self.assertEqual((found["impact"], found["risk_removed"]), (0, 0))
        (note,) = [n for n in out["notes_file"] if "no workloads" in n["note"]]
        self.assertEqual(note["about"], "pi-a")

    def test_a_blank_loss_is_counted_at_default_loss_and_a_blank_replicas_at_zero_each_named_in_the_notes(self):
        out = self.run_farm(workloads=[work("web", None, None)], default_loss=500)
        (found,) = out["patches_file"]
        self.assertEqual((found["impact"], found["downtime"]), (500, 50.0))
        self.assertEqual([n["about"] for n in out["notes_file"]], ["web on pi-a", "web on pi-a"])
        loss, replicas = (n["note"] for n in out["notes_file"])
        self.assertIn("500", loss)
        self.assertIn("replicas", replicas)

    def test_a_node_only_the_workloads_controls_or_costs_files_name_is_noted(self):
        out = self.run_farm(workloads=[*PAIR, work("web", 1, 0, node="pi-x")],
                            costs=[*COST, cost("pi-y", 1, 1, 0), cost("default", 1, 1, 0)],
                            tables={"controls": [control("M1", 0.5), control("M1", 0.5, node="pi-x")]})
        notes = {n["about"]: n["note"] for n in out["notes_file"]}
        self.assertEqual(sorted(notes), ["pi-x", "pi-y"])
        self.assertIn("controls and workloads", notes["pi-x"])
        self.assertIn("costs", notes["pi-y"])

    def test_a_negative_loss_is_refused_with_the_other_input_errors(self):
        text = self.refused({"workloads": [work("web", -5, 0)], "costs": [cost("pi-a", -1, 1, 0)]})
        self.assertEqual(len(text.splitlines()), 2)
        self.assertIn("workloads.csv line 2: loss", text)
        self.assertIn("costs.csv line 2: downtime_per_hour", text)


class CostTests(ScoreCase):
    def test_a_replica_makes_the_same_patch_cost_less(self):
        found = self.by_node(workloads=[work("web", 1000, 0), work("web", 1000, 1, node="pi-b")],
                             hosts=[host("pi-a", "1.0-1"), host("pi-b", "1.0-1")], costs=[cost("default", 100, 0.5, 0)])
        self.assertEqual((found["pi-a"]["patch_cost"], found["pi-b"]["patch_cost"]), (50.0, 25.0))

    def test_equal_shares_when_every_loss_is_zero_and_a_node_with_no_workloads_counts_all_of_the_downtime(self):
        found = self.by_node(workloads=[work("web", 0, 1), work("db", 0, 0)], costs=[cost("default", 100, 0.5, 0)],
                             hosts=[host("pi-a", "1.0-1"), host("pi-b", "1.0-1")])
        self.assertEqual((found["pi-a"]["patch_cost"], found["pi-b"]["patch_cost"]), (37.5, 50.0))

    def test_a_source_on_the_reboot_list_adds_its_reboot_cost_to_each_patch_and_another_does_not(self):
        hosts = [host("pi-a", "1.0-1", source=s) for s in ("openssl", "curl", "vim")]
        advisories = [fix(f"CVE-2099-000{n}", "2.0-1", source=s) for n, s in enumerate(("openssl", "curl", "vim"), 1)]
        out = self.run_farm(costs=[cost("pi-a", 0, 0, 30)], tables={"reboot_packages": [{"source": "openssl"}, {"source": "curl"}]},
                            hosts=hosts, advisories=advisories,
                            threats=[threat(a["cve"], 0.2) for a in advisories])
        self.assertEqual({p["source"]: (p["reboot"], p["patch_cost"]) for p in out["patches_file"]},
                         {"openssl": (30, 30.0), "curl": (30, 30.0), "vim": (0, 0.0)})

    def test_the_nodes_own_row_beats_default_and_default_beats_the_props(self):
        found = self.by_node(workloads=[*PAIR, *[{**w, "node": "pi-b"} for w in PAIR]],
                             hosts=[host("pi-a", "1.0-1"), host("pi-b", "1.0-1")],
                             costs=[cost("pi-a", 100, 0.5, 0), cost("default", 10, 1, 0)])
        self.assertEqual((found["pi-a"]["patch_cost"], found["pi-b"]["patch_cost"]), (43.75, 8.75))

    def test_a_node_with_no_costs_row_and_no_default_is_costed_from_the_props_and_named(self):
        out = self.run_farm(costs=[cost("pi-b", 100, 1, 0)], hours_per_patch=2, reboot_cost=20,
                            tables={"reboot_packages": [{"source": "openssl"}]})
        (found,) = out["patches_file"]
        self.assertEqual((found["downtime"], found["reboot"], found["patch_cost"]), (0, 20, 20.0))
        (note,) = [n for n in out["notes_file"] if "no costs row" in n["note"]]
        self.assertEqual(note["about"], "pi-a")

    def test_a_negative_score_still_appears(self):
        out = self.run_farm(costs=[cost("pi-a", 1000, 8, 0)])
        (found,) = out["patches_file"]
        self.assertEqual(found["score"], 400.0 - 7000.0)

    def test_a_negative_or_non_numeric_value_is_refused_before_the_run(self):
        self.assertIn("costs.csv line 2: reboot_cost", self.refused({"costs": [cost("pi-a", 1, 1, -1)]}))
        self.assertIn("workloads.csv line 2: replicas", self.refused({"workloads": [work("web", 1, "many")]}))
        self.assertIn("workloads.csv line 2: replicas", self.refused({"workloads": [work("web", 1, -1)]}))

    def test_the_reboot_list_ships_with_four_sources_and_the_prop_labels_name_the_missing_costs_row(self):
        text = (FARM / "reboot_packages.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(text, ["source", "linux", "raspi-firmware", "systemd", "glibc"])
        play = (FARM / "farm.yaml").read_text(encoding="utf-8")
        for prop in ("hours_per_patch", "reboot_cost"):
            line = next(row for row in play.splitlines() if row.strip().startswith(f"{prop}: {{"))
            self.assertIn("for nodes with no costs row", line)
