# Sprint 33, Phase 1 findings (UND-122, UND-124)

Measured on the sprint-33 branch at the Phase 0 commit, same machine, `.venv/bin/python -m pytest -q -p no:cacheprovider --no-cov`. The measurements are from before the UND-122 fix below.

## UND-122: the two slowest tests

| Measurement | Result |
| :--- | :--- |
| `test_sketch_dates.py::DateTests::test_no_date_is_none`, alone | 1.77 s call |
| `test_sketch_check.py::SliceTests::test_bad_conditions_say_what_is_wrong`, alone | 1.79 s call |
| Both in the full run (`tests/python`, 659 passed, 34.09 s) | 1.58 s and 1.77 s call |
| Both in the Phase 0 coverage report (coverage tracing on) | 3.47 s and 4.28 s (report durations; tracing roughly doubles them) |
| `python -X importtime -c "import src.play.dates"` | 0.31 s total, of which `import dateparser` is 0.26 s |
| `dates.to_date("not a date")`, first call then second call | 1.706 s then 0.011 s |
| `conditions` `dateparser.parse(..., settings={"RELATIVE_BASE": TODAY})`, first call then second, after `dates` is warm | 1.586 s then 0.010 s |
| `test_sketch_dates.py` with `test_no_date_is_none` deselected | 4 passed in 0.43 s (slowest remaining test 0.09 s) |
| `test_sketch_check.py` then `test_sketch_dates.py`, and the reverse order | each of the two tests still pays about 1.5 to 1.9 s in either order |

Cause, one sentence each:

Corrected cause (the conductor's measurement replaces the earlier "first parse per distinct settings" explanation, which was wrong): both tests parse text that is not a date. With `languages` unset, `dateparser` retries unparseable text in every language it knows, about 1.7 s the first time. With `languages=["en"]` the same call takes about 1 ms; text that does parse costs about 0.06 s either way.

Evidence (conductor's cProfile of the unparseable-text parse, before the fix): `dateparser` built a locale for 205 languages and made 837 `regex.compile` calls (about 4 per locale) for the one call. The profile reads about 4.4 s with the profiler on against about 1.7 s real. Neo's earlier "first parse per distinct settings" explanation is withdrawn: the second call with different settings was fast because the locales were already built, not because of the settings.

The symbols-covered and time values in the UND-124 table below were corrected by Morpheus (review of Task 1.5) to match `coverage/via-test-quality-report.html` exactly; the earlier values did not.

Fix (owner decision): `languages=["en"]` at both call sites, one constant `LANGUAGES` in `src/play/dates.py`, imported by `src/play/conditions.py`. No new test was added (owner: do not test it).

| Test, alone | Before | After |
| :--- | :--- | :--- |
| `test_no_date_is_none` | 1.77 s call | 0.02 s call |
| `test_bad_conditions_say_what_is_wrong` | 1.79 s call | 0.02 s call |

Full suite after the change: `bobp make test` 659 tests OK in 27.9 s (was 34.09 s); `bobp make lint` passes.

This is a production change (2 call sites, English only: non-English date text no longer parses), made on the owner's decision. The measurements table above is the "before" state. The earlier "nothing is changed" note no longer applies to UND-122.

## UND-124: audit of the flagged tests in `test_household_taxonomy.py` and `test_household_pins.py`

The flagged set in these two files in the Phase 0 report is **seven tests, not the expected three** (all `SLOW + OVERLAP`, none with a failure or smelly assert). The three "path does not exist" tests are in it, and the report shows they are `contained` (100% overlap) in each other and in `test_sketch_evening.py::FailureTests::test_a_missing_showings_file_is_refused_naming_it`. The other four are different scenarios. This differs from the story's expectation, so Phase 1 stops here for the audit decision (story: tell Smith and Cypher before changing anything).

| Flagged test | File | Time (s) | Symbols covered | Overlap (peer) | Distinct message asserted | Shareable? | Action taken |
| :--- | :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| `OwnersFileTests::test_a_path_that_does_not_exist_is_refused_naming_it_before_the_run_starts` | taxonomy | 0.564 | 30 | 100%, contained (relative-path test) | the absolute missing path appears in `PlayError.problems` | No: the one `load_checked(LEDGER, {}, values)` call is the behavior under test | none |
| `OwnersFileTests::test_a_relative_path_that_does_not_exist_is_named_as_typed_and_as_looked_for` | taxonomy | 0.566 | 30 | 100%, contained (evening-showings test) | `file data/nowhere.jsonl does not exist (looked for ` | No: same reason | none |
| `BadPinTests::test_a_pin_file_named_with_a_path_that_does_not_exist_is_refused_naming_it_before_the_run_starts` | pins | 0.647 | 30 | 100%, contained (relative-path test) | the missing pin path appears in `PlayError.problems` | No: same reason | none |
| `BadPinTests::test_a_category_not_in_use_stops_the_run_before_any_request_naming_the_line_and_the_value` | pins | 0.955 | 104 | 98.4% (`LedgerTests` shared run) | line and value of a pin category not in use, and no request to Jev | No: a whole early-stopping run | none |
| `OwnersFileTests::test_the_owners_file_replaces_the_shipped_one` | taxonomy | 0.864 | 52 | 93.1% (categorize shared run) | owner rows replace the shipped ones | No: reads a taxonomy built from its own additions file | none |
| `OwnersFileTests::test_a_bad_additions_file_stops_the_whole_run_before_any_request_to_jev` | taxonomy | 0.715 | 90 | 98.2% (`LedgerTests` shared run) | `line 2 has no name`, non-zero exit, Jev never asked | No: the only whole early-stopping run in the file | none |
| `NoPinFileTests::test_without_a_path_and_without_the_default_file_the_run_has_no_pins_and_says_so` | pins | 0.567 | 42 | 90.3% (categorize shared run) | the "no pinned: ... so none are used" announcement and no rows | No: changes the working directory to an empty one | none |

Why the three missing-path tests cannot share setup: the one call that takes about 0.55 s (`load_checked`: loader, schema check, play check) is the call that must refuse, and each test feeds it a different input (an absolute missing additions path, a relative one, a missing pin file) and asserts a different message. There is no shared setup to hoist; running them as `subTest` cases of one test would still make three `load_checked` calls, so it saves nothing and merges unrelated features (taxonomy and pins). The overlap flag is the report seeing the same production lines covered, not repeated setup.

Before/after times: the same as the table (nothing changed). Per-case failure reporting is unchanged because the tests are unchanged.

Proposal for the decision (Smith, Cypher through Mouse): accept "no change, with the audit table" for all seven, as the story allows (UND-124 AC5). Nothing in this phase is waiting on code.

Status: **pending owner**. The owner has not answered yes or no on "accept no change". Until they do, UND-124 is audit-only and the no-change outcome is not approved.

## Backlog candidate (Switch's note, reviewed by Morpheus)

The date stages in `stages_pair.py` raise a `TypeError` when a row's date is `None`, exactly as they do today for any unparseable date. It is not caused by this phase. Worth a backlog item (a run should name the bad row, not crash with a type error); not fixed here.
