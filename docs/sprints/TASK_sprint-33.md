# Sprint 33 Task Board: Test quality

*   **Goal**: The suite tells the owner more: the 45 missed statements in five named files get tests that assert the message a person would see; the two slowest tests are explained; the household and taxonomy/pins tests are audited and share setup only where safe. Time is recorded, not chased. No production change.
*   **Tier**: Tier 2. **Points**: about 12. **Branch**: `sprint-33` (cut, working tree not yet committed)
*   **Status**: Planned 2026-12-25; awaiting Morpheus plan review
*   **Plan**: `docs/sprints/STORY_ARCH_SPRINT33.md` (approved; UND-121..124). Sprint 32 board is archived in git history (`73d0706`), as earlier sprints were.
*   **Levels**: L1 review or gate, L2 well-bounded change, L3 judgment or new cases, L4 cross-cutting.
*   **Hard rules (every task)**: keep every distinct assertion; no coverage loss (floor: 659 tests, 98%, 79 missed); no production file is edited (a new test that exposes a bug stops the task and is reported to the owner with the failing case); smelly-assert count stays 0; Edit/Write only. A line is left uncovered only with the attempted input recorded and Morpheus's agreement.
*   **Per coding phase**: Neo impl (tests first) -> Trin UAT -> Switch security review -> Morpheus review -> one commit `Phase <N>: <summary>` (SDLC section 6 flow step 6). Gate: `bobp make check` green.

## Stage 0: SDLC Gate

- [x] **Task 0.1:** Verify `docs/SDLC.md` exists. **L1**. (*Owner: Mouse | Verification: present 2026-12-25; build/tests/gates unchanged, no mechanism change*)
- [x] **Task 0.2:** Branch `sprint-33` cut. **L1**. (*Owner: Mouse | Verification: `git branch` shows `sprint-33`*)

## Phase 0: Baseline

- [x] **Task 0.3:** Make the working tree a known commit: review the uncommitted diff (Makefile `test-coverage` target, six test files from the smelly-assert cleanup), run a fresh `bobp make test-coverage`, record in `agents/neo/` notes and CHAT: tests, coverage %, missed per file (the five named), flagged counts (smelly, slow), total run time, the two slow tests, the household and flagged taxonomy/pins times. Tracked generated `junit.xml` is not committed: `git checkout -- junit.xml` after every coverage run (stage only the Makefile and the six test files). Commit `Phase 0: baseline (smelly-assert cleanup, test-coverage target)`. **L2**. (*Owner: Neo | Trace: Sprint acceptance, baseline hazard | Verification: numbers match 659 tests, 98%, 79 missed or the difference is explained; `bobp make check` green*)
- [ ] **Task 0.4:** Verify the recorded baseline against the diff (nothing unrelated swept in; no production file), then review. **L1**. (*Owner: Trin, Morpheus*)

## Phase 1: Measure and audit (UND-122, UND-124)

- [ ] **Task 1.1:** UND-122: measure before changing anything: `--durations` for the two tests alone and in the full run, `python -X importtime`, first and second `to_date` call; write the one-sentence cause per test and the numbers into `docs/sprints/` closeout notes. No code change unless the cause is in tests or helpers. **L2**. (*Owner: Neo | Trace: UND-122 AC1-5 | Verification: numbers recorded; both tests keep every assertion*)
- [ ] **Task 1.2:** UND-124: audit table from the report's flagged tests in `test_household_taxonomy.py` and `test_household_pins.py` (test, file, time, symbol count, message, shareable?). If the flagged set is not the expected three, stop and tell Smith and Cypher through Mouse. Share setup with one `subTest` per case only where safe; messages asserted verbatim; no change is accepted. **L3**. (*Owner: Neo | Trace: UND-124 AC1-5 | Verification: table, before/after times, per-case failure still reports the others*)
- [ ] **Task 1.3:** UAT (assertions diffed, no coverage loss, run alone and reordered), security quick pass (tests only, no production file), code review, commit `Phase 1: ...`. **L1**. (*Owner: Trin, Switch, Morpheus*)

## Phase 2: Audit the household runs (UND-123)

- [ ] **Task 2.1:** Audit table for every test in `test_household.py` and `test_household_categorize.py`: reads or changes, shared or own run, action. **L3**. (*Owner: Neo | Trace: UND-123 AC1 | Verification: table lists every test in both files*)
- [ ] **Task 2.2:** Move only the read-only per-test runs onto `setUpClass` with `addClassCleanup`; changing tests keep their own run; none writes shared state. Nothing to move is accepted. **L3**. (*Owner: Neo | Trace: UND-123 AC2-6 | Verification: each file passes alone, one class, reverse class order and in the full suite; `git diff` keeps every assertion; times before and after recorded*)
- [ ] **Task 2.3:** UAT, security quick pass (offline double, no `.understudy/` reads, empty pin file), code review, commit `Phase 2: ...`. **L1**. (*Owner: Trin, Switch, Morpheus*)

## Phase 3: check.py error branches, first half (UND-121a)

- [ ] **Task 3.1:** Tests first in `test_sketch_check.py` (`CheckTests`): lines 116 (reduce without `each`; also covers 231-232), 145 (`data.segments`, `subTest` for string, bool, missing), 153-154 (unknown `initial:` with nearest hint). Each asserts path and sentence. **L3**. (*Owner: Neo | Trace: UND-121 AC1, 6-8 | Verification: `bobp make test-q ARGS="-k CheckTests"`, lines covered*)
- [ ] **Task 3.2:** Lines 177 (`to:` with `transitions:`), 182 (transition to unknown beat), 195 (`final` beat with `do:`), 219 (no path to a final beat). Try each through `Workspace.edit` first; if `load` rejects it, record the loader error and propose the line as unreachable. **L3**. (*Owner: Neo | Trace: UND-121 AC1, 6-8 | Verification: as 3.1*)
- [ ] **Task 3.3:** UAT (check.py missed lines listed before and after), security quick pass, code review including any unreachable-line proposals, commit `Phase 3: ...`. **L1**. (*Owner: Trin, Switch, Morpheus*)

## Phase 4: check.py error branches, second half (UND-121b)

- [ ] **Task 4.1:** Lines 271, 274, 282, 284 (`with:` missing key, unknown key with nearest hint, name not under `data`, wrong type; `subTest`, one message each); 289-290 (a play that calls itself); 311 (`on_empty` unknown, nearest hint). **L3**. (*Owner: Neo | Trace: UND-121 AC1, 6-8 | Verification: message text and path asserted*)
- [ ] **Task 4.2:** Lines 331-332 (decision node without `if`/`then`), 340-341 (leaf not a list), 347-348 (bad weight: string, bool, negative), 360-361 (undeclared outcome), 374 (`forbid.drop` on a combinator or candidates dimension; assert no spurious problem). **L3**. (*Owner: Neo | Trace: UND-121 AC1, 6-8 | Verification: check.py 0 missed or each remaining line listed with its attempted input*)
- [ ] **Task 4.3:** UAT, security quick pass, code review (unreachable list agreed), commit `Phase 4: ...`. **L1**. (*Owner: Trin, Switch, Morpheus*)

## Phase 5: The other four files (UND-121c)

- [ ] **Task 5.1:** `machine_runner.py` 70 (state with no stage: `LookupError` naming the state) and 89-91 (`publish` raising: recorded `failed` event and the re-raised text); `sql.py` 14, 16, 18 (DECIMAL, DATE, LIST values, one `query()` test); `sources/file.py` 12, 18, 28-29 (blank JSONL line, non-object JSON line with file and line number, undecodable CSV). Tests first, assert visible results. **L3**. (*Owner: Neo | Trace: UND-121 AC2, 3, 5-8 | Verification: the three files at 0 missed*)
- [ ] **Task 5.2:** `server.py` 276-278 (stop with no run id: 400 and body) and 333-339 (`serve_forever` announcement; KeyboardInterrupt branch listed as unreachable unless Morpheus accepts a patch). Real server on port 0 in a thread, urllib client, temp directories only. **L3**. (*Owner: Neo | Trace: UND-121 AC4, 6-8 | Verification: status and body asserted; server at target or the unreachable list*)
- [ ] **Task 5.3:** UAT, then Switch confirms with evidence that the new dashboard server tests bind loopback only, use port 0 and temp directories, and read nothing under `.understudy/` (requested at the design gate); code review, commit `Phase 5: ...`. **L1**. (*Owner: Trin, Switch, Morpheus*)

## Stage 3: Closeout

- [ ] **Task C.1:** SDLC check (`sdlc-check`; record the new `test-coverage` target in `docs/SDLC.md`, and the owner's answer on untracking `junit.xml`). **L1**. (*Owner: Tank*)
- [ ] **Task C.2:** Final `bobp make check` and `bobp make test-coverage`; closeout document `docs/sprints/CLOSEOUT_SPRINT33.md`: per-file missed before and after, before/after time table (total, two slow tests, household files, flagged tests), slow-test explanations with numbers, UND-123 and UND-124 audit tables, unreachable lines with attempted inputs, any bug a test exposed. **L2**. (*Owner: Neo, Trin | Trace: Sprint acceptance*)
- [ ] **Task C.3:** Docs groom (CHANGELOG, lesson, SDLC untouched), chat report with the report moniker. **L2**. (*Owner: Oracle*)
- [ ] **Task C.4:** User test: read the new messages as the owner would, from the closeout and the suite output. **L2**. (*Owner: Smith*)
- [ ] **Task C.5:** Retro. **L1**. (*Owner: Mouse*)
- [ ] **Task C.6:** Launch. Merge and push only when the owner asks. **L1**. (*Owner: Cypher*)
