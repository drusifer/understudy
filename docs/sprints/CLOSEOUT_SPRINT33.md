# Sprint 33 Closeout: a suite that tells the owner more

Branch `sprint-33`. Phases 0 to 5 committed (d389554, 5a68c1f, 7c1274e, 88cc5f9, 066740a, e73bc3c); one uncommitted change, the Makefile `test-coverage` recipe. Source: a fresh `bobp make check` (688 tests OK) and `bobp make test-coverage` (report `coverage/via-test-quality-report.html`, 07:26 UTC), compared with the Baseline section of `STORY_ARCH_SPRINT33.md`.

## 1. Before and after

Time is a recorded measurement, not a pass condition. Differences under about 5% are not claimed as gains.

| Measure | Baseline (Phase 0) | Now |
| :--- | ---: | ---: |
| Tests | 659 | 688 |
| Statements | 3369 | 3369 |
| Missed statements | 79 (98%) | 41 (99%) |
| Flagged tests | 23 (24 in the first report, before the smelly fixes) | 15 |
| Smelly asserts | 0 after fixes | 0 |
| Test time (report) | 65.8 s | 49.8 s |
| Pytest wall | 75.8 s | not re-measured |
| Slow tests (over 0.5 s) | 27 (38.2 s, 58% of test time) | 17 (18.1 s, 36% of test time) |

Missed statements per file:

| File | Before | Now |
| :--- | ---: | ---: |
| `src/play/check.py` | 24 | 0 |
| `src/play/sources/file.py` | 4 | 0 |
| `src/play/sql.py` | 3 | 0 |
| `src/machine_runner.py` | 4 | 0 |
| `src/dashboard/server.py` | 10 | 7 |
| All other files | 34 | 34 (unchanged, not in scope) |
| Total | 79 | 41 |

Other files still missing lines: runs 7, cli 5, chart 3, reader 3, stages 3, spending 2, jev 2, inputs 2, run 2, and one each in paths, blend, conditions, control, loader.

## 2. Outcome per story

* **UND-121 (cover the missed lines): done.** check.py, file.py, sql.py and machine_runner.py are at zero missed. server.py went from 10 to 7: the rest is `serve_forever` (lines 332 to 339), which has no seam, by Morpheus's decision; two dashboard stop tests cover what can be reached. check.py has no remaining lines; its one unreachable branch (`on_empty`) was dead code and was deleted (section 3).
* **UND-122 (slow tests): fixed.** Unparseable date text made dateparser compile regexes for all 205 locales, about 1.7 s the first time. Both call sites now pass `languages=["en"]`. Owner decision: non-English date text no longer parses. The slowest tests fell from 1.8 s to 0.02 s.
* **UND-123 (household audit): small test-side change, no cache.** Read-only runs were already shared. The one change: six written-out answers in `tests/fixtures/household/decided.json` replace running the categorizer six times; the `decided()` helper is removed.
* **UND-124 (path-does-not-exist audit): audit only, seven flagged tests.** The relative-path refusal moved to a fast unit test in `test_sketch_check`. **The owner's YES/NO on "no further change" for the remaining tests is still PENDING.**

## 3. Production changes

Three changes across five files (`dates.py`, `conditions.py`, `loader.py`, `check.py`, `vocabulary.py`); everything else is tests only.

1. `languages=["en"]` in `src/play/dates.py` (`LANGUAGES`) and `src/play/conditions.py` (UND-122).
2. `loader.unused_variables` got a `seen` guard: a play that calls itself crashed the checker with `RecursionError` (found by a new test, which failed first).
3. The dead `on_empty` branch and `ON_EMPTY` were removed.

Build change: the Makefile `test-coverage` recipe now deletes `.via/index.db*`, runs pytest with `--cov-context=test`, then `via coverage report`. In via 0.3.0 `via coverage import-contexts` is gone and `via coverage report` re-indexes, imports per-test data and writes the report, so the separate `via index .` and import lines were removed.

## 4. Found and not fixed (backlog candidates)

* `stages_pair` date stages raise `TypeError` on a `None` date.
* `categorize_merchant.yaml` checked alone, without values, crashes with a StrictUndefined JSON `TypeError` instead of a message.
* An each-row child load re-parses the YAML (about 36 ms per row; the 7 per-row loads were about 214 ms, about 5% of household test time). `DESIGN_SPRINT33_EACH_LOAD.md` says leave it.
* `household.yaml` itself is parsed 5 times (830 ms) in the 28 household tests, from `load_checked` and others (`DESIGN_SPRINT33_EACH_LOAD.md`); the bigger parse cost, not fixed.
* `serve()` defaults to 0.0.0.0 (intentional, per the Makefile dashboard target); tests now pass 127.0.0.1.
* via keeps symbols of deleted files. The Makefile still deletes `.via/index.db` first. Re-check whether the new via (0.3.0) still does this; no via request is recorded in the repo.

## 5. Process notes

* Phase 2 was committed (7c1274e) before Switch's and Morpheus's Phase 2 reviews. Switch's review ran late (02:27, no blocking findings, logged as a process miss); Morpheus's review (2.5) has not run, and tasks 2.4 and 2.5 are still unticked.
* `junit.xml` is a tracked generated file that every coverage run modifies. Owner decision pending: untrack it and add it to `.gitignore`, or leave it (restore with `git checkout -- junit.xml`).
* Agent briefs used the legacy board until Mouse migrated it to per-task files.
