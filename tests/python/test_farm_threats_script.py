import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "examples" / "farm" / "threats.py"
spec = importlib.util.spec_from_file_location("threats_script", SCRIPT)
threats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(threats)

V31 = "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"
V40 = "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"


def nvd(*vectors):
    keys = {"CVSS:4.0": "cvssMetricV40", "CVSS:3.1": "cvssMetricV31", "CVSS:3.0": "cvssMetricV30"}
    metrics = {keys[v[:8]]: [{"cvssData": {"vectorString": v}}] for v in vectors}
    return {"vulnerabilities": [{"cve": {"metrics": metrics}}]}


EPSS = {"data": [{"cve": "CVE-2099-0001", "epss": "0.02", "date": "2026-12-25"},
                 {"cve": "CVE-2099-0002", "epss": "0.31", "date": "2026-12-25"}]}
KEV = {"vulnerabilities": [{"cveID": "CVE-2099-0002"}, {"cveID": "CVE-2098-0009"}]}


class Net:
    """Saved responses by source; a source mapped to an Exception raises it. Records every url and header set."""

    def __init__(self, nvd_by_cve, epss=EPSS, kev=KEV):
        self.nvd_by_cve, self.epss, self.kev, self.calls = nvd_by_cve, epss, kev, []

    def __call__(self, url, headers=None):
        self.calls.append((url, headers or {}))
        if "first.org" in url:
            found = self.epss
        elif "cisa.gov" in url:
            found = self.kev
        else:
            found = self.nvd_by_cve[url.rsplit("=", 1)[1]]
        if isinstance(found, Exception):
            raise found
        return found


class ThreatsScriptTests(unittest.TestCase):
    def run_script(self, net, ids=("CVE-2099-0001", "CVE-2099-0002"), env=None, extra=()):
        sleeps = []
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "advisories.jsonl"
            path.write_text("".join(json.dumps({"cve": c, "source": "x"}) + "\n" for c in ids), encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = threats.main([str(path), *extra], fetch=net, sleep=sleeps.append,
                                    today=lambda: date(2026, 12, 26), environ=env or {})
        return code, out.getvalue(), err.getvalue(), sleeps

    def good(self):
        return Net({"CVE-2099-0001": nvd(V31), "CVE-2099-0002": nvd(V31, V40)})

    def test_one_row_per_cve_with_epss_kev_the_newest_vector_and_the_as_of_date(self):
        code, out, err, _ = self.run_script(self.good())
        rows = [json.loads(line) for line in out.splitlines()]
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(rows, [
            {"cve": "CVE-2099-0001", "epss": 0.02, "known_exploited": False, "cvss_vector": V31, "as_of": "2026-12-26"},
            {"cve": "CVE-2099-0002", "epss": 0.31, "known_exploited": True, "cvss_vector": V40, "as_of": "2026-12-26"}])

    def test_a_cve_repeated_in_the_advisories_is_fetched_and_written_once(self):
        net = self.good()
        _, out, _, _ = self.run_script(net, ids=("CVE-2099-0001", "CVE-2099-0001", "CVE-2099-0002"))
        self.assertEqual(len(out.splitlines()), 2)
        self.assertEqual(sum("nvd.nist.gov" in url for url, _ in net.calls), 2)

    def test_a_cve_the_sources_do_not_know_has_null_epss_and_vector(self):
        net = Net({"CVE-2099-0001": {"vulnerabilities": []}, "CVE-2099-0002": nvd(V31)}, epss={"data": []})
        _, out, _, _ = self.run_script(net)
        first = json.loads(out.splitlines()[0])
        self.assertEqual((first["epss"], first["cvss_vector"], first["known_exploited"]), (None, None, False))

    def test_epss_is_asked_in_batches(self):
        ids = [f"CVE-2099-{n:04d}" for n in range(1, threats.EPSS_BATCH + 2)]
        net = Net({c: nvd(V31) for c in ids}, epss={"data": []})
        self.run_script(net, ids=ids)
        self.assertEqual(sum("first.org" in url for url, _ in net.calls), 2)

    def test_the_nvd_is_throttled_between_requests_and_faster_with_a_key(self):
        _, _, _, slow = self.run_script(self.good())
        _, _, _, fast = self.run_script(self.good(), env={"NVD_API_KEY": "k"})
        self.assertEqual((slow, fast), ([threats.NVD_DELAY], [threats.NVD_DELAY_KEYED]))
        self.assertLess(threats.NVD_DELAY_KEYED, threats.NVD_DELAY)

    def test_the_nvd_key_is_sent_only_as_a_header_when_set(self):
        net = self.good()
        self.run_script(net, env={"NVD_API_KEY": "k"})
        nvd_calls = [(url, headers) for url, headers in net.calls if "nvd.nist.gov" in url]
        self.assertTrue(all(headers == {"apiKey": "k"} and "apiKey" not in url for url, headers in nvd_calls))
        keyless = self.good()
        self.run_script(keyless)
        self.assertTrue(all(headers == {} for _, headers in keyless.calls))

    def test_an_unreadable_source_exits_1_names_it_and_writes_nothing(self):
        boom = OSError("down")
        cases = {"EPSS": Net({}, epss=boom), "KEV": Net({}, kev=boom),
                 "NVD": Net({"CVE-2099-0001": nvd(V31), "CVE-2099-0002": boom})}
        for name, net in cases.items():
            with self.subTest(name):
                code, out, err, _ = self.run_script(net)
                self.assertEqual((code, out), (1, ""))
                self.assertIn(name, err)

    def test_a_response_of_the_wrong_shape_is_an_unreadable_source(self):
        code, out, err, _ = self.run_script(Net({}, epss={"unexpected": 1}))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("EPSS", err)

    def test_a_missing_advisories_file_or_missing_argument_exits_2(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(threats.main(["/no/such/advisories.jsonl"], fetch=self.good()), 2)
            with self.assertRaises(SystemExit) as raised:
                threats.main([])
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("advisories", err.getvalue())
