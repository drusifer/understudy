import io

from src.jev import Chosen, JevError, TypeSafeJev
from src.play.cli import main
from src.play.sources.capture import CaptureStore
from tests.python.jev_double import JevDouble
from tests.python.test_farm_chains import MITIGATIONS, NETWORK, ChainCase, control, rule
from tests.python.test_farm_patches import FARM, fix, host
from tests.python.test_farm_threats import V31, threat

OPEN = [rule("a > b", vector="network"), rule("c > d", privileges="none")]  # a network, no-privilege CVE reads both
ADVISORY = {**fix("CVE-2099-0001", "2.0-1"), "summary": "invented flaw"}


def pick(chain):
    return lambda state, instructions, options: Chosen(chain, 0.9, {name: 0.9 if name == chain else 0.1 for name in options})


class AmbiguousTests(ChainCase):
    def ask(self, jev, rules=OPEN, tables=None, **kwargs):
        tables = {"mitigations": MITIGATIONS, "chain_rules": rules, **(tables or {})}
        facts = [{**threat("CVE-2099-0001", 0.2), "freq": 0.2}]  # the beats before the threat facts are not under test
        return self.play([host("pi-a", "1.0-1")], [ADVISORY], [], tables, jev, stubs={"threat_facts": facts},
                         pieces=("likelihood_file", "notes_file"), **kwargs)

    def test_an_ambiguous_cve_reaches_jev_with_only_the_listed_chains_and_its_facts_and_the_answer_is_used(self):
        jev = JevDouble(choose_fn=pick("c > d"))
        out = self.ask(jev)
        ((kind, state, _, options),) = jev.requests
        self.assertEqual((kind, list(options)), ("choose", ["a > b", "c > d"]))
        self.assertEqual(state, {"cve": [{"cve": "CVE-2099-0001", "vector": V31, "summary": "invented flaw"}]})
        self.assertEqual([(r["chain"], r["how"]) for r in out["likelihood_file"]], [("c > d", "jev")])

    def test_the_notes_name_the_cve_jev_placed_with_the_options_offered_and_the_one_chosen(self):
        notes = self.ask(JevDouble(choose_fn=pick("c > d")))["notes_file"]
        (note,) = [n for n in notes if n["about"] == "CVE-2099-0001"]
        self.assertIn("placed by Jev on c > d (offered: a > b | c > d)", note["note"])

    def test_a_single_reading_an_owner_choice_and_a_cve_with_no_threat_row_never_reach_jev(self):
        jev = JevDouble()
        self.ask(jev, rules=[NETWORK])
        self.ask(jev, tables={"choices": [{"cve": "CVE-2099-0001", "chain": "a > b"}]})
        self.play([host("pi-a", "1.0-1")], [ADVISORY], [], {"mitigations": MITIGATIONS, "chain_rules": OPEN}, jev)
        self.assertEqual(jev.requests, [])

    def test_a_failed_read_fails_the_run_and_publishes_nothing(self):
        files = self.files([host("pi-a", "1.0-1")], [ADVISORY], [threat("CVE-2099-0001", 0.2)],
                           {"mitigations": MITIGATIONS, "chain_rules": OPEN})
        err = io.StringIO()
        code = main(["run", str(FARM / "farm.yaml"), "--out", str(self.dir / "runs"), "--with", "today=2026-12-27",
                     *(arg for name, path in files.items() for arg in ("--with", f"{name}={path}"))],
                    make_jev=lambda: JevDouble(fail=JevError("Jev could not be reached: invented")),
                    store=CaptureStore(self.dir / "cache"), stdout=io.StringIO(), stderr=err)
        self.assertEqual(code, 1)
        self.assertIn("could not be reached", err.getvalue())
        self.assertEqual({p.name for p in (self.dir / "runs").rglob("*.jsonl")} - {"events.jsonl"}, set())

    def run_main(self, *extra, make_jev):
        files = self.files([host("pi-a", "1.0-1")], [ADVISORY], [threat("CVE-2099-0001", 0.2)],
                           {"mitigations": MITIGATIONS, "chain_rules": OPEN})
        err = io.StringIO()
        code = main(["run", str(FARM / "farm.yaml"), "--out", str(self.dir / "runs"), "--with", "today=2026-12-27",
                     *(arg for name, path in files.items() for arg in ("--with", f"{name}={path}")), *extra],
                    make_jev=make_jev, store=CaptureStore(self.dir / "cache"), stdout=io.StringIO(), stderr=err)
        return code, err.getvalue()

    def test_a_run_with_no_key_and_no_capture_is_refused_before_it_starts(self):
        code, message = self.run_main(make_jev=lambda: TypeSafeJev(environment={}))
        self.assertEqual(code, 2)
        self.assertIn("TYPESAFE_API_KEY", message)
        self.assertFalse((self.dir / "runs").exists())

    def test_a_replay_with_no_capture_for_the_pass_says_to_do_a_live_run_first(self):
        (self.dir / "empty").mkdir()
        code, message = self.run_main("--replay", str(self.dir / "empty"), make_jev=lambda: None)
        self.assertEqual(code, 1)
        self.assertIn("choose_chain", message)
        self.assertIn("do a live run first", message)

    def test_a_control_does_not_change_what_jev_is_shown(self):
        jev = JevDouble()
        self.ask(jev, tables={"controls": [control("M1", 1)]})
        self.assertEqual(list(jev.requests[0][1]), ["cve"])
