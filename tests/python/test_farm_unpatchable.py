from tests.python.test_farm_patches import FarmCase, host
from tests.python.test_farm_threats import threat


def open_cve(cve, source="openssl"):
    return {"cve": cve, "source": source, "status": "open", "fixed": None}


def resolved(cve, fixed, source="openssl"):
    return {"cve": cve, "source": source, "status": "resolved", "fixed": fixed}


class UnpatchableTests(FarmCase):
    def run_play(self, hosts, advisories, threats=(), workloads=()):
        text = "workload,node,loss,replicas\n" + "".join(f"{w},{n},1,0\n" for n, w in workloads)
        (self.dir / "workloads.csv").write_text(text, encoding="utf-8")
        return self.play(hosts, advisories, threats, workloads=str(self.dir / "workloads.csv"))

    def test_open_advisories_are_listed_for_each_node_with_the_package_known_exploited_then_epss_first(self):
        out = self.run_play(
            [host("pi-b", "1.0-1"), host("pi-a", "1.0-1")],
            [open_cve("CVE-2099-0001"), open_cve("CVE-2099-0002"), open_cve("CVE-2099-0003")],
            [threat("CVE-2099-0001", 0.5), threat("CVE-2099-0002", 0.01, True), threat("CVE-2099-0003", 0.9)],
            [("pi-a", "web"), ("pi-a", "db")])
        self.assertEqual([(r["node"], r["cve"]) for r in out["unpatchable_file"]], [
            ("pi-a", "CVE-2099-0002"), ("pi-b", "CVE-2099-0002"),
            ("pi-a", "CVE-2099-0003"), ("pi-b", "CVE-2099-0003"),
            ("pi-a", "CVE-2099-0001"), ("pi-b", "CVE-2099-0001")])
        first = out["unpatchable_file"][0]
        self.assertEqual((first["source"], first["epss"], first["known_exploited"], first["workloads"]),
                         ("openssl", 0.01, True, ["db", "web"]))
        self.assertEqual(out["unpatchable_file"][1]["workloads"], [])

    def test_a_package_with_a_fixable_and_an_unfixable_cve_is_in_the_patches_and_the_unpatchable_list_each_once(self):
        out = self.run_play([host("pi-a", "1.0-1")], [resolved("CVE-2099-0001", "2.0-1"), open_cve("CVE-2099-0002")])
        self.assertEqual([p["cves_fixed"] for p in out["patches_file"]], ["CVE-2099-0001"])
        self.assertEqual([u["cve"] for u in out["unpatchable_file"]], ["CVE-2099-0002"])

    def test_an_open_advisory_for_a_package_no_node_has_is_left_out_and_an_empty_list_is_an_empty_file(self):
        out = self.run_play([host("pi-a", "1.0-1")], [open_cve("CVE-2099-0001", source="nosuchpkg")])
        self.assertEqual(out["unpatchable_file"], [])

    def test_two_runs_on_the_same_files_write_the_same_bytes(self):
        args = ([host("pi-a", "1.0-1")], [open_cve("CVE-2099-0001"), open_cve("CVE-2099-0002")], [threat("CVE-2099-0002", 0.2)])
        self.run_play(*args)
        first = self.written["unpatchable_file"]
        self.run_play(*args)
        self.assertEqual(first, self.written["unpatchable_file"])
