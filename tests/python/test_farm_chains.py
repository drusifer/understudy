import io

from src.play.cli import main
from tests.python.jev_double import JevDouble
from tests.python.test_farm_patches import FARM, FarmCase, fix, host
from tests.python.test_farm_threats import V30, V31, V40, threat

MITIGATIONS = [{"mitigation": "M1", "name": "one", "tactic": "initial-access"},
               {"mitigation": "M2", "name": "two", "tactic": "execution"},
               {"mitigation": "M3", "name": "three", "tactic": "initial-access"}]


def rule(chain, vector="*", complexity="*", privileges="*", interaction="*"):
    return {"attack_vector": vector, "complexity": complexity, "privileges": privileges, "interaction": interaction,
            "chain": chain}


def control(mitigation, maturity, node="pi-a"):
    return {"node": node, "mitigation": mitigation, "maturity": maturity}


NETWORK = rule("initial-access > execution", vector="network")


class ChainCase(FarmCase):
    def chains(self, vector=V31, rules=(NETWORK,), controls=None, choices=None, threats=None, epss=0.2):
        tables = {"mitigations": MITIGATIONS, "chain_rules": list(rules)}
        if controls is not None:
            tables["controls"] = controls
        if choices is not None:
            tables["choices"] = choices
        self.jev = JevDouble()
        if threats is not None:  # a play with its own threat rows runs the beats that read them too
            out = self.play([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], threats, tables, self.jev)
            return out["likelihood_file"], out["candidates_file"], out["notes_file"]
        # the beats under test start at the threat facts, so they stand in for the ones before (epss 0.2 or less, not exploited)
        facts = [{**threat("CVE-2099-0001", epss, vector=vector), "freq": epss}]
        out = self.play([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], [], tables, self.jev,
                        stubs={"threat_facts": facts}, pieces=("likelihood_file", "candidates_file", "notes_file"))
        return out["likelihood_file"], out["candidates_file"], out["notes_file"]

    def one(self, **kwargs):
        (row,), _, _ = self.chains(**kwargs)
        return row


class LikelihoodTests(ChainCase):
    def test_a_mature_control_on_the_first_tactic_gives_a_lower_likelihood_than_none(self):
        self.assertEqual(self.one(controls=[control("M1", 0)])["likelihood"], 0.2)
        self.assertEqual(self.one(controls=[control("M1", 0.5)])["likelihood"], 0.1)
        self.assertEqual(self.one(controls=[control("M1", 1)])["likelihood"], 0)

    def test_controls_on_more_tactics_of_the_chain_lower_it_further(self):
        row = self.one(controls=[control("M1", 0.5), control("M2", 0.5)])
        self.assertEqual((row["chain"], row["pass"], row["likelihood"]), ("initial-access > execution", 0.25, 0.05))

    def test_the_best_control_on_a_tactic_counts_and_another_nodes_controls_do_not(self):
        row = self.one(controls=[control("M1", 0.3), control("M3", 0.5), control("M1", 1, node="pi-b")])
        self.assertEqual(row["pass"], 0.5)

    def test_a_control_off_the_chain_does_not_help(self):
        self.assertEqual(self.one(rules=[rule("execution", vector="network")], controls=[control("M1", 1)])["pass"], 1)

    def test_a_node_with_no_controls_scores_zero_on_every_tactic_and_is_named_in_the_notes(self):
        (row,), _, notes = self.chains(controls=[control("M1", 1, node="pi-b")])
        self.assertEqual(row["pass"], 1)
        (note,) = [n for n in notes if "no controls" in n["note"]]
        self.assertEqual(note["about"], "pi-a")

    def test_a_cve_with_no_threat_row_has_no_chain_pass_one_and_the_unknown_frequency(self):
        (row,), candidates, _ = self.chains(threats=[], controls=[control("M1", 1)])
        self.assertEqual((row["chain"], row["how"], row["pass"], row["likelihood"]), (None, None, 1, 0.0001))
        self.assertEqual(candidates, [])


class RuleTests(ChainCase):
    def test_a_single_reading_is_placed_by_rule_and_asked_of_nobody(self):
        (row,), candidates, _ = self.chains(vector=V30, rules=[rule("a > b", vector="local")])
        self.assertEqual((row["chain"], row["how"], candidates), ("a > b", "rule", []))

    def test_the_rule_with_the_most_fixed_fields_wins(self):
        rules = [rule("broad"), rule("narrow", vector="network", privileges="none")]
        self.assertEqual(self.one(rules=rules)["chain"], "narrow")

    def test_a_wildcard_matches_any_word_and_a_wrong_word_does_not(self):
        self.assertEqual(self.one(rules=[rule("any")])["chain"], "any")
        self.assertEqual(self.one(rules=[rule("x", vector="network", complexity="high")], vector=V31)["how"], "jev")

    def test_the_words_come_from_v3_and_v4_vectors(self):
        wanted = {"V30": ("local", "high", "low", "required"), "V40": ("adjacent", "low", "none", "required")}
        for name, vector in (("V30", V30), ("V40", V40)):
            word = wanted[name]
            row = self.one(vector=vector, rules=[rule("hit", *word)])
            self.assertEqual(row["chain"], "hit", name)

    def test_two_readings_of_the_same_specificity_are_ambiguous_with_those_chains_as_candidates(self):
        rules = [rule("a > b", vector="network"), rule("c > d", privileges="none")]
        (row,), candidates, _ = self.chains(rules=rules)
        self.assertEqual(row["how"], "jev")
        self.assertEqual(candidates, [{"cve": "CVE-2099-0001", "chain": "a > b"}, {"cve": "CVE-2099-0001", "chain": "c > d"}])

    def test_the_same_chain_by_two_rules_is_one_reading(self):
        rules = [rule("a > b", vector="network"), rule("a > b", privileges="none")]
        self.assertEqual(self.one(rules=rules)["how"], "rule")

    def test_no_matching_row_is_ambiguous_among_the_chains_that_share_the_attack_vector(self):
        rules = [rule("n1", vector="network", complexity="high"), rule("n2", vector="network", privileges="high"),
                 rule("l1", vector="local")]
        _, candidates, _ = self.chains(rules=rules)
        self.assertEqual([c["chain"] for c in candidates], ["n1", "n2"])

    def test_no_matching_row_and_no_shared_attack_vector_offers_every_chain(self):
        rules = [rule("l1", vector="local"), rule("p1", vector="physical")]
        _, candidates, _ = self.chains(rules=rules)
        self.assertEqual([c["chain"] for c in candidates], ["l1", "p1"])

    def test_choices_win_over_a_rule_and_over_ambiguity(self):
        rules = [rule("a > b", vector="network"), rule("c > d", privileges="none")]
        row = self.one(rules=rules, choices=[{"cve": "CVE-2099-0001", "chain": "c > d"}])
        self.assertEqual((row["chain"], row["how"]), ("c > d", "owner"))
        _, candidates, _ = self.chains(rules=rules, choices=[{"cve": "CVE-2099-0001", "chain": "c > d"}])
        self.assertEqual(candidates, [])

    def test_choices_win_over_a_single_rule_reading(self):
        rules = [rule("a > b", vector="network"), rule("c > d", vector="local")]
        row = self.one(rules=rules, choices=[{"cve": "CVE-2099-0001", "chain": "c > d"}])
        self.assertEqual((row["chain"], row["how"]), ("c > d", "owner"))


class RefusalTests(ChainCase):
    def test_bad_controls_and_choices_are_refused_with_every_other_input_error_before_the_run(self):
        tables = {"mitigations": MITIGATIONS, "chain_rules": [NETWORK],
                  "controls": [control("M1", 0.5), control("M1", 1.5), control("M9999", 0.5)],
                  "choices": [{"cve": "CVE-2099-0001", "chain": "initial-access > execution"},
                              {"cve": "CVE-2099-0001", "chain": "no > such"}]}
        files = self.files([host("pi-a", "1.0-1")], [fix("CVE-2099-0001", "2.0-1")], [], tables)
        err = io.StringIO()
        argv = ["run", str(FARM / "farm.yaml"), "--out", str(self.dir / "runs"),
                *(arg for name, path in files.items() for arg in ("--with", f"{name}={path}"))]
        self.assertEqual(main(argv, stdout=io.StringIO(), stderr=err), 2)
        lines = err.getvalue().splitlines()
        self.assertEqual(len(lines), 4)
        self.assertIn("controls.csv line 3: maturity: 1.5 is above the maximum 1", lines[0])
        self.assertIn("controls.csv line 4: mitigation: 'M9999'", lines[1])
        self.assertIn("choices.csv line 3: cve:", lines[2])
        self.assertIn("choices.csv line 3: chain:", lines[3])
        self.assertFalse((self.dir / "runs").exists())
