# Trin State — Sprint 17 Phase 5

## Context
- User authorized proceeding with UAT and test-plan review, explicitly reinforcing test pyramid and lints.
- Reviewed UND-54 AC1–5, current UAT plan, controller/CLI tests, Mouse state (stale Sprint 16; task.md remains current), and Oracle lesson about real-data sign conventions.
- Expanded docs/sprints/UAT_PLAN_SPRINT17.md with a layer-by-layer coverage matrix and six Phase 5 cases. Unit/model coverage owns deterministic rules; existing real MCP/SQLMesh/DuckDB integration owns persistence and output; CLI process smoke owns imports/exit codes. Live Jev quality remains owner acceptance, not proven by doubles.
- Added three fast CLI unit tests: option forwarding/success JSON with AsyncMock only at controller boundary, run-failure exit/error formatting, and real chmod 0555 preflight refusal before source validation. Added category-confidence assertion to the existing shared controller run; no new end-to-end success/scale scenarios.
- First QA run passed 81 Python tests, no skips, 84.322s; existing 4,700-pair case ran in 18.40s. The Make target has no supported Python test filter, so existing integration/scale cases were necessarily repeated; future Tank task should add filtering. Prior unchanged 302 JS / 29 SQLMesh evidence was reused.
- Configured `bobp make lint` passed 2026-10-27 22:52:14 (ESLint). Python has no configured linter. No new lint dependency or gate was added.
- Important defect DEF-UND54-01 (Major): UND-54 AC4 forbids private output under data/ or tracked source folders. `_check_writable` in src/etl/controller.py:58 checks only directory and OS permissions. `--out <checkout>/src` is accepted by Python CLI. Both CLI and direct controller call this helper, so fix belongs in the common preflight.
- Added failing UNIT reproduction in tests/python/test_etl_cli.py: test_output_in_a_tracked_source_directory_is_refused_without_starting_the_controller. Controller is an AsyncMock; no files are written into src. Actual exit0 vs expected2.
- Final run: `bobp make test-py`, 82 tests in 84.444s, 81 pass/1 fail, no skips, 2026-10-27 22:54:36. Captured evidence at agents/trin/phase5_destination_regression.log. Scale case 18.29s.
- judge-trace target is absent from Makefile/help (already noted by earlier sprint QA); no trace audit or UAT pass claimed. Further acceptance execution halted on the defect.

## Current Task
- Status: Phase 5 UAT FAILED; QA investigation complete, targeted fix awaiting diagnosis confirmation per fix skill. Implementation remains uncommitted from prior turn.
- No production code edits in this QA increment, no live Jev calls, private-data reads, commits, pushes or merges.
- Modified this increment: tests/python/test_etl_cli.py (new unit coverage + failing regression), tests/python/test_controller.py (confidence assertion), docs/sprints/UAT_PLAN_SPRINT17.md, this state and chat artifacts. New captured log in agents/trin/. Preserve prior Phase 5 source/dependency/CLI/doc changes recorded in agents/neo/state.md.
- QA does not approve task 5.2 or send a product pass to Smith/Morpheus while the regression fails.

## Next Steps
1. Neo obtains diagnosis confirmation as required by agents/skills/fix/SKILL.md before production edits: destination validation is missing, not a file-permission issue.
2. Proposed fix: reject project data/ and tracked/unignored project output folders before source reads; keep build/ and explicit external output folders working; resolve symlinks. Add unit allowed/forbidden/symlink cases; do not multiply full pipeline runs for path rules.
3. Verify the failing regression turns green through the project Makefile, then run the configured lints. Avoid repeating unchanged JS/model suites unless a relevant production change or required gate justifies it.
4. Resume Trin UAT at UAT-UND-54-04. Execute one actual `bobp make run` missing-input refusal smoke (no Jev call) to close the Make front-door gap. Record results and remaining live-owner limitations. Address missing judge-trace tooling without claiming a trace audit occurred.
5. On QA pass, checkpoint and hand off to Smith usability review and Morpheus phase review. Mouse owns task.md updates. No publishing without owner instruction.

---
## Update 2026-11-01
Wrote docs/TEST_STRATEGY.md (233 tests, 13 s, gates via bobp make check, known gaps). Next: Sprint 21 UAT plan after the fact; Sprint 22 UAT plan up front; probe SEC-001 fix.

---
## Sprint 22 close 2026-11-01
Sprint 22 UAT plan done (docs/sprints/UAT_PLAN_SPRINT22.md); browser check is test-browser. Next: UAT plan for Sprint 21 after the fact; probe SEC-002/005 expiries.

---
## Sprint 33 Phase 0 UAT (Task 0.4) 2026-12-25 - PASS
Commit d389554 scope: Makefile, six test files, STORY_ARCH_SPRINT33.md only; no src/, no junit.xml change (junit.xml is tracked since ccfd9ab, untouched), no secrets.
Assertions: all seven hardenings strengthen (no weakening or removal). `checked == 60` is sound (4x4x4 grid minus 4 zero-weight points; comment explains); `len(wrong)==10`, `len(cases)==13` and `drawn == range(6)` are loop-ran guards, mildly brittle to table growth but intended. New `{"none": 1.0}` assertion and teens `assertIn` are real behaviour checks.
Run: the six files pass (31, 10, 4, 15, 18, 17 tests) and `bobp make lint` passes. Full suite and coverage not rerun (Neo's 659 / 98% / 79 missed matches the existing .coverage: per-file misses sum to 79).
Makefile test-coverage: rm index, via index, pytest cov, import-contexts, report; sane.
Finding (doc, minor): STORY_ARCH_SPRINT33.md line 11 says the five target files are check 24, server 10, runs 7, chart 3, sql 3 = 47. The story tasks (lines 45-49) target check 24, file.py 4, sql 3, server 10, machine_runner 4 = 45. chart.py 3 and runs.py 7 are missed but not targeted; file.py and machine_runner.py are targeted but omitted from line 11. Real list: chart 3, runs 7, server 10, spending 2, jev 2, machine_runner 4, paths 1, blend 1, check 24, cli 5, conditions 1, control 1, inputs 2, loader 1, run 2, file 4, reader 3, sql 3, stages 3 = 79. Fix line 11 to the targeted set (Neo or Oracle, not blocking).


---
## Sprint 33 Phase 1 UAT (Task 1.3) 2026-12-25 - PASS
Diff: src/play/dates.py (new `LANGUAGES = ["en"]` with explanatory comment, used in `to_date`) and src/play/conditions.py (imports it, used in `when`); no tests/ change (git status clean for tests/); nothing removed. Rest is docs/board/state/CHAT.
Behaviour (venv python): ISO, `01/02/2026` (month-first, 2026-01-02), `January 2, 2026` parse; condition reader parses `17:00` (2000-01-01 17:00), `2026-01-02`, `2026-01-02 19:30`. `"not a date"` returns None in 0.001 s (both paths, warm; findings measure 1.7 s before, 0.02 s test call after).
What stops parsing: non-English date text. `janvier 2, 2026`, `2 janvier 2026`, `2 Januar 2026` return None with languages=["en"] and 2026-01-02 without it. Accepted by owner decision.
Run: test_sketch_dates + test_sketch_check, both orders: 33 passed each (about 1.9 s). `bobp make lint` passes. Full suite/coverage not rerun (Neo: 659 OK).
Findings doc: no leftover "no production file changed" claim; the line "nothing is changed" refers to the UND-124 audit and line 32 says it no longer applies to UND-122. UND-124 audit: the seven flagged tests, files and times (0.564-0.951) match the report; overlap labels are slow-overlap. Minor (non-blocking): the "Symbols covered" column (50,125,72,111,62,52,69) differs from the report's `cov` (52,134,80,120,69,52,69 for the same tests); pins 0.572/taxonomy 0.575 rows OK. Fix the numbers or label the column. No judgement on UND-124 approval (owner pending).
Next: Switch *sec review 1.4, then Morpheus. Board not ticked, nothing committed.


---
## Sprint 33 Phase 2 UAT (Task 2.3) 2026-12-25 - PASS
Scope: tests/python/household_fragment.py, test_household.py, FINDINGS_SPRINT33_PHASE2.md; `git diff --stat -- src` empty (no production change; the two hotspots only reported, owner wants fast unit tests for them next).
Assertions: diff has no assertion line removed or changed; only addClassCleanup, dead duplicate `cls.summary` removed (final `cls.summary` is still spend_total's, same value), and the cache.
Leak check: `categorize` default path deep-copies the row; the shared JevDouble is returned uncopied but tests only read `.requests` (questions() builds a new list), and cache key is the merchant JSON so changed plan/jev/merchant is fresh. Six household files: normal, reversed, `-p no:randomly` 80 passed each (9.9 s); classes one at a time all pass; cross-file class combo passes. Minor risk: a future test mutating `double.requests` of a default answer would leak; note only.
Audit table: counts match files (28 + 16 = 44; Ledger 16, Spending 5, TransferBasis 4, TwoStep 10, WhatTheHousehold 4, Export 2, NothingForReview 1, Missing 1, PathValue 1); six rows spot-checked OK. `bobp make lint` passes. Full suite/coverage not rerun (Neo: 659 OK, 25.0 s).
Next: Switch *sec review 2.4.


---
## Sprint 33 Phase 3 UAT (Task 3.3) 2026-12-25 - PASS
Scope: eight new CheckTests in tests/python/test_sketch_check.py + FINDINGS_SPRINT33_PHASE3.md. `git diff --stat` shows no src/ file (only agents/ chat+state and the test file).
Coverage (ctrace, this file only): lines 116, 145, 153-154, 177, 182, 195, 219, 231-232 no longer missed; check.py 312 stmts, 41 missed, 87% (findings doc says 68 -> 41, matches).
Messages: every test asserts the beat path (e.g. scene.beats.write) plus the user-facing sentence; the two "nearest" tests also assert "did you mean '...'". None is a bare assertRaises.
Mutation (scratch exec of a mutated check.py copy in the scratchpad, repo untouched, git status unchanged): changing the message or condition made the test fail for all 7 mutated tests (both/transitions, no-path, reduce condition, final-beat, segments, initial nearest-suffix, unknown-to nearest-suffix); unmutated control passed, so the harness is valid.
Independence: file normal, `-p no:randomly`, reversed order each 36 passed (17 subtests); each of the seven new tests alone passes. `bobp make lint` passes. Full suite not rerun (Neo OK).
Next: Switch *sec review 3.4. Nothing committed, board not ticked.


---
## Sprint 33 Phase 4 UAT (Task 4.3) 2026-12-25 - PASS
Src diff is exactly three changes: loader.py `unused_variables(..., seen: frozenset[Path])` guard, check.py `blend` on_empty branch + ON_EMPTY import deleted, vocabulary.py ON_EMPTY deleted. `grep -rn ON_EMPTY src tests examples` is empty (only docs: design + findings prose).
Guard (a): self-call test fails on HEAD loader (RecursionError, scratch copy in the scratchpad `pre/`), passes with the guard; disabling the guard condition in a scratch copy fails it again. `seen` is an immutable frozenset rebuilt per call (`seen |= {...}` rebinds), so it is a path-based recursion stack, not a global visited set: diamond a->b,c->d reports d twice (via b and via c); play calling d twice reports d twice; x->y->x gives "play x.yaml calls itself", no crash. Only the back-edge of a cycle is skipped.
(b)/(c): `on_empty: bogus` refused by schema at load (new test). `on_empty: skip|fail|fallback` each checked ok on a scratch coffee_week. CLI: `bin/understudy check` ok for tests/fixtures/coffee/coffee_week.yaml, examples/evening/evening.yaml, seating.yaml, and household.yaml with --with amex_account/since/monarch/amex. Child files check alone fail for missing inputs (categorize_merchant: StrictUndefined JSON TypeError, same on HEAD src; pre-existing, not Phase 4).
Coverage (ctrace, this file): check.py 309 stmts, 26 missed, 92% (was 41). Matches the findings doc.
Tests: 11 new (36 -> 47), not 12 as in the brief. No duplicates: missing-key / unknown-key / wrong-type are three different messages; forbid and leaf-row-key both hit the "not a declared outcome" helper from two call sites with different paths. Minor: the unknown-`with`-key test asserts no "did you mean", so it survives removal of `_nearest` (mutant lived); not a defect.
Mutation (scratch): message/condition broken for 9 of 10 test-mutants, all failed; the one survivor is the note above.
Independence: file normal, `-p no:randomly`, reversed ids, each of the 11 alone: 47 passed. `bobp make lint` passes. Full suite not rerun (Neo: 677 OK).
Next: Switch *sec review 4.4. Nothing committed, board not ticked.


---
## Sprint 33 Phase 5 UAT (Task 5.3) 2026-12-25 - PASS
`git diff --stat -- src` empty. Coverage (ctrace, 21 related test files, 328 passed): machine_runner 58 stmts 0 missed (was 4), sql 24/0 (was 3), file 24/0 (was 4), server 230 stmts, 7 missed = lines 332-339 `serve_forever` (was 11 lines incl. 276-278; matches Neo's 8 lines). The four new files alone leave other lines missed (covered by other test files); target lines 70, 89-91, 14/16/18, 12/18/28-29, 276-278 are all hit.
Assertions: each asserts message/status+body/recorded manifest (publish failure: status, failed_beat, error; stop: 200 + body + launcher got the run id; no id: 400 + {"problem": ...} + launcher never called).
Server tests: temp project dirs, cache in temp `.understudy` (not the repo's), port 0, cleanups close the server (shutdown then server_close, LIFO). Finding (minor, pre-existing HttpTest.setUp, not new): `serve(...)` is called without host so it binds the 0.0.0.0 default, not 127.0.0.1; Neo's new tests inherit it. Suggest `host="127.0.0.1"` in setUp (Neo, not blocking) and Switch to note.
Mutation (scratch copy tree in scratchpad `m/`, repo untouched): 6 of 6 killed: no-stage message, publish failed_beat, decimal->str, None-drop removed, blank-line skip removed, stop guard disabled.
Independence: each file alone, new-files order and reverse (56 passed), each of the 11 new tests alone pass. `bobp make lint` passes. Full suite not rerun (Neo: 688 OK).
Next: Switch *sec review 5.4. Nothing committed, board not ticked.


---
## Sprint 33 Closeout verify (C.2a) 2026-12-25 - PASS after 8 corrections
Verified CLOSEOUT_SPRINT33.md against report JSON (688 tests, 49.845 s, 15 flagged, slow 17 / 18.1 s / 36.3%, no smells) and coverage (3369 stmts, 41 missed, per-file table sums right, 34 other). src diff = dates, conditions, loader, check, vocabulary; Makefile diff matches; all six hashes exist. Corrected: baseline flagged (23, not 30), time 65.8, wall 75.8, slow 27/38.2 s (no source for 65.4, 30, 25-28), each-load 36 ms (not 26-36), household.yaml 5 parses is within the 28 household tests, via-request claim unsupported (reworded), Phase 2 process note (Switch ran late 02:27; Morpheus 2.5 not run), "three" production changes across five files. UND-124 pending and junit.xml notes present. Next: Tank *devops sdlc-check.

---
## Sprint 34 Phase 1 UAT (S34-1.5) 2026-12-27 - FAIL (one defect)
PASS: UND-125 AC1-8 and FW-1 (sample run gives 3 patches incl. epoch and tilde; open, unknown-package ignored; bad hosts/advisories refused exit 2, nothing written; cap "and 7 more"; unique/min/max/in/values messages good; in: typo gives nearest name); 745 tests + lint green.
D1 (blocks 1.6): validate.py pattern `(a+)+$` on 70-char value hangs >60s; LONGEST=1000 does not bound time; test uses 100k and misses it. Needs real time bound.
D2 minor: malformed JSON line aborts that file's other row problems, message uses full path. D3 nit: missing key says "is required but blank". Unverified: ResourceWarning (ruamel unclosed file) in full test output, origin not checked.
Next: after Neo fixes D1/D2 re-run repro ($scratchpad g/q.yaml), then post @Switch *sec review S34-1.6.

## S34-1.5 re-UAT 2026-12-27 - PASS
D1-D3 fixed (pattern removed, refused by check as unknown key; JSONL bad lines per line, bare file name; missing vs blank apart). Repros q/p/cap/malformed/missing all as expected; 746 tests + lint green. Open note: ARCH FW-3 table and UND-126 AC5 still name `pattern` (CVSS vector); needs Morpheus/Mouse. Handed to Switch S34-1.6. ResourceWarning is test_launcher/runs.py:191, backlog.

---
## PACK 2026-12-29 (Sprint 34)
### Context
S34-1.5 Phase 1 UAT: PASS after Neo fixed D1-D3 (pattern removed from FW-3, JSONL per-line errors with bare file name, missing vs blank worded apart). UND-125 AC1-8, FW-1, FW-3 verified; 746 tests + lint green. Scratch repros in the session scratchpad (g/p.yaml, g/q.yaml, f/ farm copy). Open: ARCH FW-3 table and UND-126 AC5 still name `pattern` (Morpheus/Mouse). ResourceWarning is test_launcher/runs.py:191 (backlog). Never git stash or move the working tree; use git diff or scratchpad copies.
### Current Task
None active. S34-1.5 done; handed to @Switch *sec review S34-1.6.
### Next Steps
1. Wait for Neo's Phase 2 build, then run S34-2.3 (UAT for phase 2) via `bobp handoff trin S34-2.3`.
2. Verify against the phase.md criteria with real runs and bad inputs; read messages as the farm owner; full gate once (`bobp make test`, `bobp make lint`).
3. File defects with exact repro to Neo via bobp chat; on PASS hand off to Switch.

## Sprint 34 Phase 2 UAT (S34-2.3) 2026-12-29 - PASS
- Ran `bobp make test ARGS="test_farm_*.py"` (26 OK; ARGS is the discover -p pattern, no test-q target) and `bobp make check` (766 OK, lint and secrets clean). Ran the sample farm.yaml end to end (today=2026-12-27): patches, notes, unpatchable written.
- Criteria checked: urgency ignored, KEV floor, missing threat row note, stale note, vector check naming CVE and value, bad EPSS refused with the other input errors (exit 2), bad `today` exit 1 naming the value, unknown `--with` exit 2, unpatchable order and split with patches, empty list is an empty file, same bytes on rerun.
- Notes (not defects): `freq` is the largest freq among a patch's CVEs while epss/known_exploited are the worst CVE's (arch is silent; phase 3 must pick). Worst-CVE ordering puts a KEV CVE with null EPSS after a non-KEV one with any EPSS. Stale boundary (exactly stale_days) untested.
- Next: @Switch *sec review phase 2, then @Morpheus *lead review (S34-2.4).

---
## Sprint 34 Phase 3 UAT (S34-3.3) 2026-12-29 - PASS
Reviewed S34-3.1/3.2 (uncommitted). 50 farm tests (test_farm_*.py) and `bobp make check` (790 tests) green; judge double only, no live Jev. All phase.md criteria covered by tests. Reader.py change (replay with no capture raises JevError "do a live run first") confirmed and tested. Notes: choices row with no threat row gets a chain but no likelihood row (conductor: keep; untested); Jev-placement count is derivable only from notes rows. Next: Switch S34-3.4, then Morpheus S34-3.5 and commit.

---
## Sprint 34 Phase 4 UAT (S34-4.3) 2026-12-29 - PASS
Reviewed S34-4.1/4.2 (uncommitted: farm.yaml scoring beats, reboot_packages.csv, sample costs.csv, test_farm_scoring.py 16 tests). Hand-checked ARCH s6: impact 4000, P 0.1 -> 400.00; D=(500+3000)/4000=0.875 -> 43.75; score 356.25; two CVEs 1-(0.9)(0.94)=0.154 -> 616.00; all asserted. Replica pair 50 -> 25; negative score listed; two patches one node each full reboot; all note kinds; negative/non-numeric refused with other input errors; nits 3 and 6 asserted. `bobp make check` 806 OK, 84 s. No live Jev. Speed NOTE (not a defect): scoring tests ~0.9 s each (14.6 s for 16): whole play per test (~17 DuckDB connects plus farm.yaml parse), cost is the engine, not the fixtures. Per owner rule a faster shape is possible without src changes: run only the four scoring beats' SQL on tiny invented tables, and drop duplicate default-case runs (worked example run in 3 tests). Offered to Mouse as a backlog item. Next: Switch S34-4.4.

---
## Sprint 34 Phase 5 UAT (S34-5.4) 2026-12-29 - PASS
Reviewed S34-5.1/5.2/5.3 (uncommitted: tables.py, Sink format/columns, say action, sql.py column quoting, check.py sinks()/declarations(), farm.yaml report/totals). `bobp make test ARGS="test_farm_*"` 75 OK, `test_play_*` 90 OK, `bobp make check` 833 OK. Verified by test_farm_report.py: 16 fields in order; rank score desc then node (pi-a, pi-c tie at 200, pi-b -300); cumulative 200/400/600; break_even true/true/false; header-only csv/text on nothing_to_patch with outcome and summary "worth patching (score above zero): 0" (plain 0, accepted deviation); exactly four files; byte-identical second run; failed run publishes no report.*; formats declared on stage; no format = jsonl so existing plays unchanged (full suite green). Hand check: loss 1000 x EPSS 0.2 = 200 risk removed; pi-b downtime 500 -> -300. Not filed: csv formula-leading names (Morpheus decision). Note: check does not refuse a missing format (no format = jsonl, per conductor rule); phase.md wording "missing" is thereby relaxed. Next: Switch S34-5.4 security review then Morpheus S34-5.5 and commit.
