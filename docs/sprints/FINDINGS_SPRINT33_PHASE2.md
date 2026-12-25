# Sprint 33, Phase 2 findings (UND-123): the household runs

Measured with `.venv/bin/python -m pytest -q -p no:cacheprovider --no-cov`, same machine, on the Phase 1 commit (5a68c1f) for "before". Profiles are `cProfile` (`python -m cProfile -o <file>.prof -m pytest <test> -q`), read with `pstats`; the profiler inflates wall time about 1.3 to 1.7 times, so shares are from the profile and seconds are from un-profiled runs.

## Profile finding (before the audit decided anything)

Six cold runs, one per slow test or class: `SpendingTests::test_a_run_with_no_spending_writes_an_empty_file`, `NothingForReviewTests`, `MissingCategoryTests`, `LedgerTests` (shared run), `WhatTheHouseholdMakesOfThemTests`, `TwoStepTests`. No sleeps, polls, duckdb, network or regex storms appear in any of them. Two shared hotspots do, in all six:

| Profile (total, profiler on) | ruamel `YAML.load` cumulative (calls) | `load_mcc` cumulative (calls) | `iso18245._find_mcc_in_csv` own time (calls) |
| :--- | ---: | ---: | ---: |
| SpendingTests empty-file test (6.20 s) | 2.55 s (17) | 0.76 s (7) | 0.60 s (41,377) |
| NothingForReviewTests (5.00 s) | 1.81 s (12) | 0.67 s (6) | 0.52 s (35,466) |
| MissingCategoryTests (3.56 s) | 1.34 s (8) | 0.11 s (1) | 0.09 s (5,911) |
| LedgerTests (5.44 s) | 1.97 s (15) | 0.78 s (7) | 0.61 s (41,377) |
| WhatTheHouseholdMakesOfThemTests (6.83 s) | 2.56 s (18) | 1.37 s (13) | 1.11 s (76,843) |
| TwoStepTests (5.30 s) | 1.95 s (13) | 0.86 s (8) | 0.68 s (47,288) |

1. **Pure-Python YAML parsing of the sketches** (`src/play/loader.py:_parse`, ruamel `typ="safe"`, called from `load_checked`). 8 to 18 loads per test process, 35 to 40 percent of each profile. Every `load_checked` re-renders and re-parses `household.yaml` (29 KB) or a child (7 KB) with different values, so the `_template` cache does not help.
2. **`load_mcc()` rebuilt on every call of the `mcc` stage** (`src/play/stages_rows.py:447`, calling `iso18245`, which scans its CSV about 6,000 times per call). 13 to 20 percent of each profile, 6 to 13 calls. Un-profiled, one `load_mcc()` is 0.09 s.
3. Per merchant, `categorize()` loads the child sketch (about 0.13 s un-profiled: YAML plus the MCC list). The default `decided()` is 0.80 s (6 merchants), `merchants_of()` 0.19 s, `household()` 0.40 s once.

Both hotspots are in `src/` (a production change to fix: a C YAML loader or a cached MCC list). **Not changed. Reported for the owner.** Candidates, for a decision: cache `load_mcc()` (pure function of installed package data), and/or use ruamel's C `CSafeLoader` where available.

### What the profile says about the test-side fix

The same default work is repeated across tests in one process: the default-script `decided()` runs in `test_household_crosswalk.CrosswalkTests`, `test_household.SpendingTests` and `WhatTheHouseholdMakesOfThemTests`, and `TwoStepTests` runs the same default `categorize` for the same six merchants. That is about 0.8 s four times, plus what only a changed script needs. It is deterministic, read-only data, so it can be computed once per process in the test helper (the same way `household()` already is). That is the helper change made below; it adds no assertion change.

## UND-123 AC1: audit table (every test in the two files; 44 tests)

Time is the pytest duration of the test or of the class setup, un-profiled, before the change. "Shared run" means the class builds its data once in `setUpClass`; "own run" means each test builds its own.

### `tests/python/test_household.py` (28 tests)

| Test | Reads or changes | Run | Time | Action |
| :--- | :--- | :--- | ---: | :--- |
| `LedgerTests` (all 16: `test_it_runs`, payments and open balance, both-exports record, card payment link, link candidates, transfers, not-a-transfer, kinds, transfer basis, per-account totals, net spending, review one-line-per-merchant, review top two, judgments file gone, refund links, transfers not asked) | reads | one shared whole run in `setUpClass` | 1.32 s once | already shared; `tearDownClass` replaced by `addClassCleanup(temporary.cleanup)` (cleans up even if setup fails midway) |
| `TransferBasisTests` x4 (label misleads, misleading category still links, card payment alone, owner pin to Household: Transfer) | each changes the Monarch export or the pins | own run per test (0.03 to 0.06 s each) | 0.2 s | none: each feeds its own changed input; cheap |
| `SpendingTests` x4 reading tests (one line per category, only the tool's categories, income not in list, shares add to one) | read | shared in `setUpClass` | 0.87 s once | already shared; cleaned a dead double assignment of `cls.summary` (same values read) |
| `SpendingTests::test_a_run_with_no_spending_writes_an_empty_file` | changes `since=2027-01-01`, whole run | own run | 0.41 s | none: changed input, publishing is the behavior under test |
| `NothingForReviewTests::test_when_jev_is_sure_of_every_merchant_the_review_list_is_empty` | changes Jev's answers (`sure`) | own run | 0.82 s | none: a different script cannot share the default run |
| `MissingCategoryTests::test_a_monarch_file_without_a_category_column_stops_before_any_request_to_jev` | changes the export; whole early-stopping run | own run | 0.44 s | none: the early stop is the behavior under test |
| `PathValueTests::test_a_with_value_naming_a_file_relative_to_where_you_run_is_made_absolute` | reads | no run | under 0.01 s | none |

### `tests/python/test_household_categorize.py` (16 tests)

| Test | Reads or changes | Run | Time | Action |
| :--- | :--- | :--- | ---: | :--- |
| `TwoStepTests` x9 reading the shared answers (asked group then name, group step shows names, no-fit never asked a name, both above 0.7, under 0.7 but ahead, under 0.4, least sure probability, no-fit is none_of_these, chosen is in the clean list) | read | shared `answers` in `setUpClass` | 0.77 s once | already shared; now each merchant's default answer comes from the helper's per-process cache |
| `TwoStepTests::test_two_close_answers_send_the_merchant_to_review_even_when_the_top_one_is_over_point_four` | changes the script (`plan`) | own call | 0.13 s | none: a changed plan is always worked out fresh |
| `WhatTheHouseholdMakesOfThemTests` x3 (placed merchant records, review merchant keeps records, review list names guess) | read | shared `rows`, `records`, `review` in `setUpClass` | 0.84 s once | already shared; default `decided()` now from the cache |
| `WhatTheHouseholdMakesOfThemTests::test_close_answers_are_in_the_review_list_with_the_top_probability` | changes the script (`plan`) | own run | 0.82 s | none: changed plan, own run |
| `ExportCategoriesAreNotUsedTests::test_what_jev_is_given_about_a_merchant_holds_no_export_category` | reads module-level `MERCHANTS` | module-level once | under 0.01 s | none |
| `ExportCategoriesAreNotUsedTests::test_the_same_merchants_are_given_to_jev_whatever_the_export_says` | changes the export (scrambled) | own `merchants_of` | 0.05 s | none: changed input |

Result: every read-only per-test run in the two files was already on `setUpClass` before this phase; the only 2.2 change is `LedgerTests` moving to `addClassCleanup`. Changing tests keep their own runs. No test writes shared state; each whole run uses its own temporary directory, an empty pin file and the offline scripted double.

## UND-123 AC2-6: changes and times

Changes:

- `tests/python/household_fragment.py`: `categorize()` caches the default-script answer per merchant for the process (`_default_answer`, keyed on the merchant's JSON; callers get a deep copy of the row and the shared double, which tests only read); a given `plan` or `jev` is worked out fresh (`_ask`, the old body unchanged).
- `tests/python/test_household.py`: `LedgerTests` uses `addClassCleanup`; `SpendingTests.setUpClass` no longer assigns `cls.summary` twice.
- No `src/` change. No assertion removed or changed (`git diff` shows only the lines above).

| Measure | Before | After |
| :--- | ---: | ---: |
| `test_household.py` alone | 5.56 s, 5.42 s (28 passed) | 5.44 s (28 passed) |
| `test_household_categorize.py` alone | 4.17 s, 4.33 s (16 passed) | 3.33 s (16 passed) |
| `test_household_crosswalk.py` alone (cache cannot help: it is the first caller) | 2.29 s, 2.31 s | 2.30 s |
| the three files together | 9.07 s | 6.77 s |
| full suite, `bobp make test` (Phase 1 figure before) | 27.9 s, 659 tests | 25.0 s, 659 tests OK |

Orders run: each file alone; the three files in reverse file order; the classes in reverse order within both files; `LedgerTests`, `SpendingTests`, `TwoStepTests` and `WhatTheHouseholdMakesOfThemTests` one class at a time; all pass. `bobp make lint` passes. The full suite ran once.

## Not done and why

The remaining household cost is the two production hotspots above (YAML parse and `load_mcc`), which sit in `src/`. Per the owner's rule this is reported, not changed.
