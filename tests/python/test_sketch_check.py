import shutil
import tempfile
import unittest
from pathlib import Path

from src.paths import ROOT
from src.play import conditions
from src.play.check import check, load_checked
from src.play.loader import PlayError, load

FIXTURES = ROOT / "tests" / "fixtures" / "coffee"


class Workspace:
    """A copy of the coffee fixtures that a test can break on purpose."""

    def __init__(self):
        self._directory = tempfile.TemporaryDirectory()
        self.dir = Path(self._directory.name)
        for item in FIXTURES.iterdir():
            if item.is_file():
                shutil.copy(item, self.dir / item.name)
        self.sketch = self.dir / "coffee_week.yaml"

    def edit(self, old: str, new: str, file: str = "coffee_week.yaml") -> "Workspace":
        path = self.dir / file
        text = path.read_text(encoding="utf-8")
        assert old in text, f"{old!r} not in {file}"
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        return self

    def problems(self) -> list[str]:
        return check(load(self.sketch))

    def close(self):
        self._directory.cleanup()


class CheckTests(unittest.TestCase):
    def workspace(self) -> Workspace:
        space = Workspace()
        self.addCleanup(space.close)
        return space

    def assert_problem(self, problems, *fragments):
        joined = "\n".join(problems)
        for fragment in fragments:
            self.assertIn(fragment, joined)

    def test_the_coffee_sketch_and_its_subsketch_are_clean(self):
        self.assertEqual(check(load(FIXTURES / "coffee_week.yaml")), [])
        self.assertEqual(check(load(FIXTURES / "weather_change.yaml")), [])

    def test_an_unknown_stage_names_the_path_and_the_nearest_stage(self):
        problems = self.workspace().edit("action: split_by_share", "action: split_by_shar").problems()
        self.assert_problem(problems, "scene.beats.split_trade.do.map.action", "map.split_by_shar", "map.split_by_share")

    def test_a_leaf_option_that_is_not_declared_names_its_row(self):
        problems = self.workspace().edit("size: large,  weight: 0.5", "size: larg,  weight: 0.5").problems()
        self.assert_problem(problems, "scene.beats.match_orders.with.entries[0].decide.then.drink[0].size", "'larg'", "'large'")

    def test_leaf_weights_must_add_up_to_one(self):
        problems = self.workspace().edit("weight: 0.5 }", "weight: 0.9 }").problems()
        self.assert_problem(problems, "drink", "add up to 1.4, not 1")

    def test_segment_shares_must_add_up_to_one(self):
        problems = self.workspace().edit("share: 0.30", "share: 0.40").problems()
        self.assert_problem(problems, "data.segments", "add up to 1.1, not 1")

    def test_a_missing_source_file_is_refused(self):
        space = self.workspace()
        (space.dir / "last_week_sales.jsonl").unlink()
        self.assert_problem(space.problems(), "stage.sales", "does not exist")

    def test_a_relative_path_that_does_not_exist_is_named_as_typed_and_as_looked_for(self):
        space = self.workspace()
        problems = check(load(space.sketch, variables={"sales": "data/nowhere.jsonl"}))
        self.assert_problem(problems, "stage.sales", "file data/nowhere.jsonl does not exist (looked for ")

    def test_an_unknown_operator_suggests_the_nearest(self):
        problems = self.workspace().edit("segment: { eq: students }", "segment: { eqq: students }").problems()
        self.assert_problem(problems, "unknown operator 'eqq'", "did you mean 'eq'")

    def test_a_write_to_a_file_the_stage_does_not_write_is_refused(self):
        problems = self.workspace().edit("do: { write: ingredients }", "do: { write: ingredientz }").problems()
        self.assert_problem(problems, "scene.beats.write.do.write", "'ingredientz' is not a file the stage writes",
                            "'ingredients'")

    def test_a_write_to_a_file_the_play_reads_is_refused(self):
        problems = self.workspace().edit("do: { write: ingredients }", "do: { write: sales }").problems()
        self.assert_problem(problems, "scene.beats.write.do.write", "'sales' is not a file the stage writes")

    def test_a_beat_that_reads_a_written_file_is_refused(self):
        problems = self.workspace().edit("with: { from: sales,", "with: { from: ingredients,").problems()
        self.assert_problem(problems, "scene.beats.split_trade.with.from",
                            "'ingredients' is a file the play writes (`access: write`); no beat reads it")

    def test_a_beat_that_reads_a_beat_in_the_flow_is_refused(self):
        problems = self.workspace().edit("with: { from: sales,", "with: { from: to_ingredients,").problems()
        self.assert_problem(problems, "scene.beats.split_trade.with.from", "'to_ingredients' is a beat in the scene's flow")

    def test_two_beats_writing_one_file_are_refused(self):
        twice = "      do: { write: ingredients }\n      to: again\n    again:\n      do: { write: ingredients }\n      to: done\n"
        problems = self.workspace().edit("      do: { write: ingredients }\n      to: done\n", twice).problems()
        self.assert_problem(problems, "scene.beats.again.do.write", "'ingredients' is already written by beat 'write'")

    def test_a_scene_that_never_ends_is_refused(self):
        problems = self.workspace().edit("    done:\n      final: true\n", "    done:\n      to: weather\n").problems()
        self.assert_problem(problems, "no beat is final")

    def test_a_reduce_on_a_beat_read_by_others_without_each_is_refused(self):
        folded = "    done:\n      final: true\n    folded:\n      do: { map: { action: recipes } }\n" \
                 "      reduce: { action: concat, into: x }\n"
        problems = self.workspace().edit("    done:\n      final: true\n", folded).problems()
        self.assert_problem(problems, "scene.beats.folded.reduce",
                            "`reduce` folds the iterations of an `each`, and this beat has none")

    def test_segments_that_are_not_named_numeric_shares_are_refused(self):
        for label, old, new in (("a string share", "share: 0.30", "share: lots"),
                                ("a bool share", "share: 0.30", "share: true"),
                                ("a missing share", "{ name: students,      share: 0.30,", "{ name: students,")):
            with self.subTest(label):
                problems = self.workspace().edit(old, new).problems()
                self.assert_problem(problems, "data.segments", "every segment needs a name and a numeric share")

    def test_an_initial_beat_that_is_not_in_the_flow_suggests_the_nearest(self):
        problems = self.workspace().edit("initial: weather", "initial: wether").problems()
        self.assert_problem(problems, "scene.initial", "beat 'wether' is not in the scene's flow", "did you mean 'weather'")

    def test_a_beat_with_both_to_and_transitions_is_refused(self):
        both = "      to: match_orders\n      transitions: [{ to: done }]\n\n    match_orders"
        problems = self.workspace().edit("      to: match_orders\n\n    match_orders", both).problems()
        self.assert_problem(problems, "scene.beats.split_trade", "a beat has `to:` or `transitions:`, not both")

    def test_a_beat_that_goes_to_an_unknown_beat_suggests_the_nearest(self):
        problems = self.workspace().edit("      to: split_trade\n", "      to: split_trad\n").problems()
        self.assert_problem(problems, "scene.beats.weather.to", "beat 'split_trad' is not in the scene's flow",
                            "did you mean 'split_trade'")

    def test_a_final_beat_that_does_something_is_refused(self):
        problems = self.workspace().edit("    done:\n      final: true\n",
                                         "    done:\n      final: true\n      do: { write: ingredients }\n").problems()
        self.assert_problem(problems, "scene.beats.done", "a final beat does nothing and goes nowhere")

    def test_a_beat_with_no_path_to_a_final_beat_is_named(self):
        problems = self.workspace().edit("      to: done\n", "      to: weather\n").problems()
        self.assert_problem(problems, "scene.beats.write", "no path from here reaches a final beat")

    def test_a_decider_that_is_not_a_beat_performing_a_play_is_refused(self):
        problems = self.workspace().edit("from: weather", "from: write").problems()
        self.assert_problem(problems, "entries[1].from", "not a beat that performs a play")

    def test_a_called_play_that_writes_nothing_is_refused(self):
        give = "      to: give\n    give:\n      do: { write: temp_weights }\n      to: done\n"
        problems = self.workspace().edit(give, "      to: done\n", "weather_change.yaml").problems()
        self.assert_problem(problems, "scene.beats.weather.do.play", "play weather_change.yaml writes no file")

    def test_a_forbid_that_drops_an_unknown_option_is_refused(self):
        problems = self.workspace().edit("caffeine: { ne: none }", "caffeine: { ne: nonee }").problems()
        self.assert_problem(problems, "forbid[0].drop.caffeine.ne", "'nonee'", "'none'")

    def test_a_jev_beat_must_read_other_pieces(self):
        problems = self.workspace().edit("{ from: last_week }", "{ from: last_wek }", "weather_change.yaml").problems()
        self.assert_problem(problems, "scene.beats.weather_change.with.state.last_week.from", "'last_wek'")

    def test_a_call_to_a_missing_play_is_refused(self):
        space = self.workspace()
        (space.dir / "weather_change.yaml").unlink()
        self.assert_problem(space.problems(), "scene.beats.weather.do.play", "no play file weather_change.yaml")

    def test_a_play_that_calls_itself_is_named_and_does_not_crash(self):
        problems = self.workspace().edit("play: weather_change.yaml", "play: coffee_week.yaml").problems()
        self.assert_problem(problems, "scene.beats.weather.do.play", "play coffee_week.yaml calls itself")

    def test_a_blend_on_empty_that_is_not_a_policy_is_refused_when_the_play_loads(self):
        space = self.workspace().edit("        forbid:\n", "        on_empty: bogus\n        forbid:\n")
        with self.assertRaises(PlayError) as caught:
            space.problems()
        self.assertIn("'bogus' is not one of ['fail', 'fallback', 'skip']", "\n".join(caught.exception.problems))

    def test_a_stage_missing_a_required_with_key_names_it(self):
        problems = self.workspace().edit("field: drinks, ", "").problems()
        self.assert_problem(problems, "scene.beats.split_trade.with", "map.split_by_share needs 'field'")

    def test_a_stage_with_an_unknown_with_key_suggests_the_nearest(self):
        problems = self.workspace().edit("field: drinks,", "feild: drinks, field: drinks,").problems()
        self.assert_problem(problems, "scene.beats.split_trade.with.feild",
                            "map.split_by_share has no 'feild' (did you mean 'field'?)")

    def test_a_data_name_that_is_not_under_data_suggests_the_nearest(self):
        problems = self.workspace().edit("segments: segments", "segments: segmentz").problems()
        self.assert_problem(problems, "with.segments", "'segmentz' is not under data (did you mean 'segments'?)")

    def test_a_with_value_of_the_wrong_type_is_refused(self):
        problems = self.workspace().edit("field: drinks,", "field: 5,").problems()
        self.assert_problem(problems, "scene.beats.split_trade.with.field", "5 must be a str")

    def test_a_decision_node_without_if_and_then_is_refused(self):
        problems = self.workspace().edit("if:\n                segment: { eq: students }\n              then:",
                                         "foo:\n                segment: { eq: students }\n              bar:").problems()
        self.assert_problem(problems, "match_orders.with.entries[0].decide",
                            "a decision node is `if` / `then` / `else`, or a leaf with `drink`")

    def test_an_empty_leaf_is_refused(self):
        problems = self.workspace().edit("drink:\n                  - { temp: iced, size: large,  weight: 0.5 }\n"
                                         "                  - { temp: iced, size: medium, weight: 0.2 }\n"
                                         "                  - { temp: hot,  size: medium, weight: 0.3 }",
                                         "drink: []").problems()
        self.assert_problem(problems, "entries[0].decide.then.drink", "a leaf is a list of weighted rows")

    def test_a_leaf_row_without_a_weight_is_refused(self):
        problems = self.workspace().edit("{ temp: iced, size: large,  weight: 0.5 }", "{ temp: iced, size: large }").problems()
        self.assert_problem(problems, "entries[0].decide.then.drink[0]", "a row needs a weight that is a number, 0 or more")

    def test_a_leaf_row_key_that_is_not_an_outcome_suggests_the_nearest(self):
        problems = self.workspace().edit("temp: iced, size: large,", "tempp: iced, size: large,").problems()
        self.assert_problem(problems, "drink[0].tempp", "'tempp' is not a declared outcome (did you mean 'temp'?)")

    def test_a_forbid_on_an_outcome_that_is_not_declared_is_refused(self):
        problems = self.workspace().edit("caffeine: { ne: none }", "caffeinee: { ne: none }").problems()
        self.assert_problem(problems, "forbid[0].drop.caffeinee", "'caffeinee' is not a declared outcome")


class ShapeTests(unittest.TestCase):
    def load_text(self, text: str):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.yaml"
            path.write_text(text, encoding="utf-8")
            with self.assertRaises(PlayError) as caught:
                load(path)
            return path, str(caught.exception)

    def test_a_play_without_a_scene_is_refused_with_the_file_and_path(self):
        path, said = self.load_text("name: bad\n")
        self.assertIn(f"{path}: (top): 'scene' is a required property", said)

    def test_every_old_key_is_refused_as_an_unknown_key(self):
        """No back-compat: a file written before plays is refused like any typo (UND-105 AC2)."""
        for old in ("sources: {}", "sinks: {}", "inputs: {}", "machine: { initial: a, states: { a: { final: true } } }"):
            with self.subTest(old=old):
                _, said = self.load_text(f"name: old\n{old}\nscene: {{ initial: a, beats: {{ a: {{ final: true }} }} }}\n")
                self.assertIn(f"'{old.split(':')[0]}' was unexpected", said)
        for beat, word in (("{ do: { map: { action: x } }, then: a }", "then"), ("{ final: true, states: {} }", "states")):
            with self.subTest(beat=beat):
                _, said = self.load_text(f"name: old\nscene: {{ initial: a, beats: {{ a: {{ final: true }}, b: {beat} }} }}\n")
                self.assertIn(f"'{word}' was unexpected", said)
        for do in ("{ sketch: { file: x } }", "{ sink: { name: x } }"):
            with self.subTest(do=do):
                _, said = self.load_text(f"name: old\nscene: {{ initial: a, beats: {{ a: {{ do: {do}, to: b }}, "
                                         "b: { final: true } } }\n")
                self.assertIn("scene.beats.a.do", said)
        _, said = self.load_text("name: old\nstage: { x: { kind: stage } }\nscene: { initial: a, beats: { a: { final: true } } }\n")
        self.assertIn("prop 'x': unknown kind 'stage'", said)

    def test_a_name_on_the_stage_and_in_the_scene_is_refused(self):
        _, said = self.load_text("name: twice\nstage: { a: { kind: file, path: a.jsonl } }\n"
                                 "scene: { initial: a, beats: { a: { final: true } } }\n")
        self.assertIn("scene.beats.a: 'a' is also on the stage", said)

    def test_a_jev_beat_in_the_flow_is_refused(self):
        _, said = self.load_text("name: ask\nscene:\n  initial: a\n  beats:\n"
                                 "    a: { do: { jev: { question: choice } },\n"
                                 "         with: { instructions: x, criteria: { y: y, n: n }, state: {} }, to: b }\n"
                                 "    b: { final: true }\n")
        self.assertIn("scene.beats.a: a Jev beat is performed when another beat reads it", said)

    def test_invalid_yaml_is_refused_without_a_traceback(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.yaml"
            path.write_text("name: [unclosed\n", encoding="utf-8")
            with self.assertRaises(PlayError) as caught:
                load(path)
            self.assertIn("is not valid YAML", str(caught.exception))

    def test_a_source_override_replaces_the_file_for_one_load(self):
        with tempfile.TemporaryDirectory() as directory:
            other = Path(directory) / "other.jsonl"
            other.write_text('{"drinks": 5}\n', encoding="utf-8")
            sketch = load_checked(FIXTURES / "coffee_week.yaml", {"sales": str(other)})
            self.assertEqual(sketch.sources["sales"].path, other)
        self.assertEqual(load(FIXTURES / "coffee_week.yaml").sources["sales"].path.name, "last_week_sales.jsonl")

    def test_an_override_for_an_undeclared_source_is_refused(self):
        with self.assertRaises(PlayError) as caught:
            load(FIXTURES / "coffee_week.yaml", {"salez": "x.jsonl"})
        self.assertIn("salez is not a file on the play's stage", str(caught.exception))


class SliceTests(unittest.TestCase):
    def test_a_slice_stays_text_and_is_a_valid_operand(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "s.yaml"
            path.write_text(
                "name: s\ndata: { band: 70:30 }\nscene:\n  initial: a\n  beats:\n    a: { final: true }\n", encoding="utf-8")
            self.assertEqual(load(path).data["band"], "70:30")
        self.assertEqual(conditions.problems({"temp": {"in": ["80:90"]}}, "if"), [])
        self.assertEqual(conditions.problems({"temp": {"in": ["70:30"]}}, "if"), [])

    def test_a_list_of_values_and_the_other_operators_are_checked(self):
        self.assertEqual(conditions.problems({"job": {"in": ["nurse", "driver"]}}, "if"), [])
        self.assertEqual(conditions.problems({"merchant": {"has": "coffee"}}, "if"), [])
        self.assertEqual(conditions.problems({"or": [{"a": {"eq": 1}}, {"not": {"b": {"gt": 2}}}]}, "if"), [])
        self.assertEqual(conditions.problems({"a": {"eq": 1}, "b": {"lt": 2}}, "if"), [])

    def test_bad_conditions_say_what_is_wrong(self):
        for bad, fragment in (
            ({"age": {"lt": "young"}}, "needs a number"),
            ({"age": {"lt": 1, "gt": 0}}, "exactly one operator"),
            ({"temp": {"in": []}}, "list of values or a slice"),
            ({"temp": {"in": ["80:90", "x"]}}, "not both"),
            ({"and": []}, "needs a list"),
            ("segment = students", "is a mapping"),
        ):
            with self.subTest(bad=bad):
                self.assertTrue(any(fragment in message for _, message in conditions.problems(bad, "if")), bad)


if __name__ == "__main__":
    unittest.main()
