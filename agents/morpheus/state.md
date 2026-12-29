# Morpheus State

## Context
- 2026-10-17: Owner wants to reproduce a household transaction-cleaning workflow with Understudy; Google Sheets is only an input/output adapter. The procedure covers raw preservation, transaction-source reconciliation, merchant/category lookup maps, human review, calendar dedupe/trip grouping, travel tagging, and merchant consolidation.
- VIA/docs inspection: current `decide.join` merges remembered answer facts by one exact key; ADR-0017 caps retained rows at 500. It is not a general relational join and the core has no general map/group transform pipeline. Current decision gates can filter candidates but do not perform batch ETL.
- Owner's principle: quantitative/deterministic work uses logic; qualitative choices use Jev. Critical correction: raw input will not contain normalized merchant/category mappings. Understudy must discover those mappings and any new categories as it evaluates data.
- Revised decision boundary: deterministic joins/extractions run first; for each unknown merchant/descriptor, Jev judges the enriched raw evidence, selects an existing category or proposes a new category, and proposes a contextual mapping. The run builds a provisional mapping/taxonomy as it proceeds and reuses it for subsequent matching rows; conflicts or low-confidence cases remain review items. At the end, validate and preview the learned rules before optionally promoting them for future runs. Multi-service merchants require contextual mappings, not a global merchant-only rule.
- Owner prefers adopting an existing ELT tool with YAML-described configuration over implementing general-purpose join/map/group operators. Candidate scan: SQLMesh defines models in SQL files and project config in YAML; dbt also uses SQL models plus YAML configuration; dlt supports joins and transformations but its transforms are Python-defined. None makes all transformations declarative YAML. Key integration question: Jev-derived mappings are run-time outputs, so they need a persisted/staged decisions table that SQL models consume in a deterministic pass; they cannot be assumed to exist as static config before evaluation.
- Owner accepts SQL + YAML config and suggests MCP calls to populate the database. Existing Understudy MCP target is an interactive tool-choosing client: it can call an MCP source, but its current flow is not a paginated bulk loader. Prefer a deterministic MCP ingestion adapter/tool that fetches pages into DuckDB raw tables, then hand only unique/unknown entities to Jev for judgement and persist decisions; SQLMesh consumes raw and decision tables. Correct capability limit: current Jev integration selects from bounded supplied candidates and cannot invent arbitrary category labels or map text, so the discovery story needs an explicit proposal mechanism/review step and must not claim free-form generation.
- Owner clarifies pagination is below ETL ops: source hydration should normalize MCP fetches and fully materialize DuckDB before logic begins, in named stages; a later state transition may request more data before its next logic step. Domain fit: orchestration owns stage dependencies and explicit data-demand transitions; source adapters own cursors/pages/retries; each completed hydration stage yields a run-scoped database snapshot to SQLMesh/decision steps. Keep fetch scope/results/checkpoints recorded so resumed or audited runs are reproducible.
- Owner sets scale boundary: the transaction sheet (about 4.7k rows) is near the larger workload Understudy should handle for now; this is not an enterprise-scale platform. Prefer straightforward local DuckDB materialization and bounded staged fetches; avoid distributed/warehouse/complex checkpoint architecture unless measured need emerges.
- Owner resolves category creation: provide Jev a rich, explicit category/subcategory taxonomy to choose from; use `Misc` when none fits. No free-form category invention is needed. Jev's output must be validated against the supplied taxonomy, and learned merchant mappings can be reused within the run.
- Owner defers Google Sheets integration but chooses two provided CSVs with overlapping transactions as Sprint 16 inputs: one Monarch export and one Amex export. Preserve source identity/provenance while reconciling the overlap. Keep full household CSVs out of version control and add Sheets/MCP source and sink adapters later.
- Workbook has 8 tabs and thousands of rows. It and the procedure contain household financial and travel data; keep full exports out of the repo, use sanitized fixtures in tests, and use an owner-controlled production copy for a live run.
- No architecture/story artifacts drafted yet. Main worktree is on `main` with prior dashboard, test-guidance, chat, and persona edits uncommitted; sprint branch handling must avoid sweeping those into this work.

## Current Task
- 2026-10-27: Sprint 16 launched and merged. Sprint 17 architecture drafted in `docs/sprints/ARCH_SPRINT17.md` (stories UND-49..55, approved at Smith Gate 1): SQL (SQLMesh) owns pairing, transfers, refund candidates; Python MCP source servers; Jev for refund originals, category fit/choice, MCC naming; JSONL result. Controller language decided by a Phase 0 spike (python-statemachine YAML, typesafe-sdk probabilities, mcp Python SDK, MCC list source/licence). Awaiting Smith Gate 2. ADR-0038/0039 to record via Oracle.
- Earlier status: Sprint 16 Phase 1 and Phase 2 reviews passed. Phase 2 UAT passed; closeout is pending.
- Phase 1 review: Owner redirected hydration to CSV → internal flat JSONL → SQLMesh. The converter preserves normalized transaction fields, source name, source row number, and the full original flat source row. Users still provide CSV; arbitrary or nested JSONL is not supported. Tank's approved Python environment is in use; SQLMesh JSONL loading was verified in a synthetic CLI run.
- Phase 1 gates: Trin UAT passed (2 Monarch + 2 Amex input rows; 1 match, 2 unmatched; ambiguous and invalid-key model cases; missing-file exit before run creation). JS 303, Python 3, SQLMesh model test, and lint pass. No Phase 1 defects found. `bobp make judge-trace` is absent from this worktree's Makefile and is recorded as a tooling gap, not a feature blocker.
- Phase 2 review: Trin UAT passed using synthetic data (JS 309, SQLMesh category model, end-to-end with Jev double); final lint passed after fixing comparator and switch-case lint issues. Code matches ADR-0037: CSV snapshots -> internal flat JSONL -> SQLMesh/DuckDB reconciliation -> distinct bounded Jev taxonomy decisions -> run-scoped map -> final SQL and review export. No live Jev or personal CSV used.
- Phase 2 architecture doc review found stale planning claims; fixed command shape, runtime approval/probe status, restart behavior (clean new run only), accepted decisions, and ADR consequences. No code defects found. UAT plan now records Phase 2 UAT and Morpheus review as passed.
- Artifacts updated: `docs/sprints/ARCH_SPRINT16.md`, ADR-0037 in `docs/DECISIONS.md`, `docs/sprints/UAT_PLAN_SPRINT16.md`, and `task.md`.
- Review verdict: PASS, no changes requested before Phase 2.

## Next Steps
1. Mouse updates `task.md`: Phase 2 Tasks 2.2 and 2.3 are complete, with references to the UAT verdict and review; then proceed with sprint closeout tasks.
2. Tank runs the required clean setup and `bobp make check`, recording results in `docs/SDLC.md`.
3. Oracle grooms the sprint artifacts and archives the chat report; Smith runs the owner-facing acceptance gate; personas record retrospectives and backlog items; Cypher posts launch only after gates pass.
4. Keep private CSV/transaction data under ignored `build/runs/`; do not add owner exports to git or CHAT.

---
## Update 2026-11-01
Wrote docs/ARCH.md (system-wide, from the code). Debt listed: thin event stream, console stream cap and headers, untested page.js, unaudited deps. Next: Sprint 22 arch (UND-79 access secret with Switch) after Gate 1.

---
## Sprint 22 close 2026-11-01
ARCH_SPRINT22 built as designed; ADR-0049. Revisit: launcher lock during check. Next: Sprint 23 architecture (events v2) when asked.

---
## Sprint 33 architecture 2026-12-25
Tier 2 test-quality sprint; Architecture written in docs/sprints/STORY_ARCH_SPRINT33.md. Findings: UND-123 mostly already shared (setUpClass exists; audit first); UND-124 premise off (three path tests, not five; find the five from the report); slow tests are dateparser's first-parse load (~1.7 s), outside tests. Unreachable candidates: server.py 338-339 only, others need evidence. No build-env change. Next: Smith Gate 2, then Mouse plan, then Morpheus plan review.

---
## Sprint 33 plan review 2026-12-25
PLAN verdict: APPROVE (two wording fixes in task.md: junit.xml handling in 0.3, SDLC test-coverage note in C.1). Handoff posted to Neo for Phase 0. Next: review Phase 0 baseline (Task 0.4), then per-phase code reviews; agree any unreachable-line list.

---
## Sprint 33 Phase 0 review 2026-12-25
Task 0.4 code review of d389554: PASS. Guards (checked==60, len(cases)==13, len(wrong)==10) are acceptable: they stop a loop going vacuous, and 60 = 64 grid points less 4 both-zero is commented. Makefile test-coverage recipe sound (clean index, coverage, import-contexts, report); trailing shell comments harmless. Baseline numbers consistent (24+10+3+4+4=45). Nits: sprint doc status still says Draft, line 11 target list (Trin). Next: Neo Phase 1; Mouse/conductor tick 0.4.

---
## Sprint 33 Phase 1 review 2026-12-25
Task 1.5 PASS. LANGUAGES in dates.py (dates imports neither conditions nor play modules; no cycle), comment accurate, minimal. Findings doc: added cProfile evidence, fixed time/symbol columns from report, UND-124 recorded as pending owner. Backlog candidate: stages_pair.py TypeError on None date. dateparser cache: no further action. Next: Neo Phase 2.

---
## Sprint 33 each-load design 2026-12-25
Profiled the per-row `load` in `_run_each`: 36 ms (YAML 27, shape 4, Jinja 2). In the 28 household tests it is 7 loads, 214 ms of 3.78 s (~5%). No simple fix: link_refund loops, review_score/seating put values inside strings/defaults, so parse-once+substitute fails; row-as-piece is a Tier 1 language change (~33 ms/row). Recommended NO to Neo. Doc: docs/sprints/DESIGN_SPRINT33_EACH_LOAD.md. Next: owner decides; otherwise continue Phase 2 review.

---
## Sprint 33 check.py seams design 2026-12-25
Probed every missed line: 12 of 14 groups reached by a one-line coffee edit (no extraction). 311 on_empty is dead (schema enum refuses first): delete with ON_EMPTY. 289-290 self-call: _Checker finds it, then loader.unused_variables recurses to RecursionError (real bug; guard with seen set, own commit). Doc: docs/sprints/DESIGN_SPRINT33_CHECK_SEAMS.md. Next: Neo writes nine tests, deletes dead branch, fixes loader guard; I review.

---
## Sprint 33 Phase 3 review 2026-12-25
Task 3.5 PASS. Eight new CheckTests are one behavior each, assert path plus message (plus suggestion where relevant), no duplication with existing tests; subTest only in the segments test (shared shape). Findings doc accurate. 36 passed. Next: Neo Phase 4.

---
## Sprint 33 Phase 4 review 2026-12-25
Task 4.5 PASS. Loader guard: per-path stack (seen is passed down, not shared, so diamonds still report), compares resolved paths, minimal. ON_EMPTY fully gone from src/tests (only design/findings prose). Fixed the unknown-with-key test to use a near-miss key and assert 'did you mean'. 47 passed, lint clean. Backlog: categorize_merchant.yaml checked alone (StrictUndefined JSON TypeError) deserves a docs/BACKLOG.md item (same area as stages_pair None-date). Next: Neo Phase 5.

---
## Sprint 33 Phase 5 review 2026-12-25
Task 5.5 PASS. New tests one behaviour each, meaningful assertions, no duplication (stop tests new in HttpTest; follow existing call/serve helpers). host="127.0.0.1" is a one-argument change at 10 serve( sites. SEAM DECISION: none. serve_forever (server.py ~334-340) is already thin: serve() and announce() are the extracted, tested seams; the rest is thread start, join, KeyboardInterrupt->shutdown, and `bobp make dashboard` / cli._dashboard call it as the one process-blocking entry. Injecting a join would only test a mock. Leave the 7 lines as the documented unreachable remainder. Next: Tank sdlc-check, then commit `Phase 5:`.

---
## Sprint 33 Phase 2 late review 2026-12-25
Task 2.5 PASS (run after commit 7c1274e). (1) Three json.loads one-liners kept: a shared constant would load at import for every household_fragment user; KISS. (2) Both edited-fixture tests still prove their names: 0.45 Store row gives below_0.7; all-placed 0.95 rows give empty review. (3) Drift gap closed: added TwoStepTests test comparing real categorize() level/probability/status to decided.json for all six merchants (reuses cls.answers, no extra Jev run); ANSWERS moved up in test_household_categorize.py. 53 tests OK, lint clean. Next: Smith *user test.

---
## Sprint 34 architecture 2026-12-27
Wrote docs/sprints/ARCH_SPRINT34.md and ADR-0068..0071 (Proposed). Design: one general `map.sql` (DuckDB) + `map.debian_rank` (python-debian; DuckDB Python UDFs need numpy, so no UDF) carry all formulas in farm.yaml; FW-2 csv/txt writers by extension with `columns`; FW-3 `reduce.stop` + `reduce.say`; FW-4 `each` `unanswered: mark` + optional Jev key. Formulas in section 6 (P = 1 - prod(1 - L); redundancy D = sum share/(1+replicas)). Re-total 32 pts, 6 phases. Open: owner must approve platform additions (story said raise it). Next: Smith Gate 2; then Mouse plan; Morpheus PLAN review; Switch threat pass (SQL lock, Jev sees public CVE facts only, threats.py sends CVE ids).

---
## Sprint 34 arch revised 2026-12-27 (owner decisions 16-20)
ARCH_SPRINT34.md rewritten, ADR-0068..0071 Accepted. FW-1 map.sql+debian_rank; FW-2 explicit `format:` on written files; FW-3 declared `columns:` validation on stage files (exit 2 before start, all problems, plus `values`/`pattern` extras); FW-4 `say` action kind; old FW-4 (unanswered:mark) dropped, Jev key stays required. 31 pts (story 19 + platform 12), 6 phases. Section 12 lists story deltas for Cypher. Next: Cypher story edits, Smith Gate 2, Mouse plan.

---
## Sprint 34 plan review 2026-12-27
APPROVE with 5 fixes sent to Mouse (reboot_packages.csv; today = SQL CAST, no CLI change; format absent=jsonl; owner key+go before S34-6.2; S34-1.3 one task, split if third round). ARCH sec 5 and story input table updated. Next: Neo S34-1.1 after Mouse applies fixes.

---
## Sprint 34 Phase 1 review (S34-1.7) 2026-12-27
APPROVE. FW-1 (stages_sql, sql.py), FW-3 (validate.py, check, cli, file/reader, schema, PLAYS.md), UND-125 (farm.yaml, sample, advisories.py) match ARCH; no farm words in src/play; new tests 63 in ~2 s. ARCH fixed: section 7 still said declared pattern (now SQL beat, run fails exit 1); recorded SEC-011 name rule, 20-problem cap, in: suggestion limits (20 values vs first 1000), CVSS-in-SQL; ADR-0068/0071 updated. Story delta for Cypher: UND-126 AC5 vector part = fails the run naming CVE and value (exit 1), not collected before start. Conductor commits Phase 1.

---
## PACK checkpoint (Sprint 34, after Phase 1)
### Context
- Sprint 34 = farm vulnerability play (branch sprint-34). Owner decisions 1-20 closed (docs/sprints/OWNER_DECISIONS_FARM_PLAY.md). Design: docs/sprints/ARCH_SPRINT34.md (formulas sec 6, chain sec 7, phases sec 10); ADR-0068..0071 Accepted. Platform: FW-1 map.sql+map.debian_rank, FW-2 `format:` on written files (absent = jsonl), FW-3 declared `columns:` validation (no `pattern`; names plain per SEC-011; 20-problem cap), FW-4 `say` action kind. Jev key/capture required (no unanswered:mark). Reboot list = reboot_packages.csv. Malformed `today` fails the SQL CAST (exit 1); malformed CVSS vector fails the run in a SQL beat. S34-6.2 needs owner key + go-ahead for one live Jev read.
- Plan approved (S34-1.7 plan review fixes sent to Mouse). Board: agents/tasks/sprint-34/ (42 tasks, 8 phases).
### Current Task
- Phase 1 (FW-1, FW-3, UND-125) reviewed APPROVE and committed as e3dcc6e. Idle awaiting the Phase 2 review.
### Next Steps
1. On `*lead review S34-2.5` (UND-126a, UND-130): run `bobp handoff morpheus S34-2.5`; check farm.yaml threat beats against ARCH sec 6 item 1 (base, window, unknown_epss, stale note), vector-check beat, unpatchable order, notes piece, `--with today` handling; no farm words in src/play; tests small.
2. Later: S34-3.5 (chain SQL vs sec 6 items 2-4 and sec 7; Jev facts carry only CVE id/vector/summary; missing-capture message), S34-4.5, S34-5.7, S34-6.6.
3. Cypher still owes the story deltas (ARCH sec 12 + UND-126 AC5 vector split).

---
## Sprint 34 Phase 2 review (S34-2.5) 2026-12-29
APPROVE (not committed; conductor commits `Phase 2:`). farm.yaml threats/unfixed/threat_facts/notes/unpatchable beats match ARCH sec 6 item 1; no src change; tests small. DECISION on `freq`: a patch's freq = max freq over its CVEs (the highest-frequency CVE, possibly a KEV CVE with lower EPSS); worst_cve/epss/known_exploited/chain stay the highest-EPSS CVE per ARCH sec 9 (spec). Phase 3 uses freq as is; Phase 5 report must not imply the epss column drives risk. Stale boundary (as_of = today - stale_days) untested: low, S34-6 may add.
### Next Steps
1. Later reviews: S34-3.5, S34-4.5, S34-5.7, S34-6.6 (run `bobp handoff morpheus <ID>`).
2. Cypher still owes the story deltas (ARCH sec 12 + UND-126 AC5 vector split).

---
## Sprint 34 Phase 3 review (S34-3.5) 2026-12-29
APPROVE (not committed; conductor commits `Phase 3:`). farm.yaml chain beats match ARCH sec 6 items 2-4 and sec 7; make check 790 OK. DECISION (Trin note, AC7): the Jev-placed count needs no new field; the UND-131 summary counts the `asked` rows (or notes rows "placed by Jev") in SQL. Accepted untested: a choices row with no threat row gets a chain but no likelihood row.
### Next Steps
1. Later reviews: S34-4.5, S34-5.7, S34-6.6 (`bobp handoff morpheus <ID>`).
2. Cypher still owes the story deltas (ARCH sec 12 + UND-126 AC5 vector split).

---
## Sprint 34 Phase 4 review (S34-4.5) 2026-12-29
APPROVE (not committed; conductor commits `Phase 4:`). Scoring SQL matches ARCH sec 6 items 5-9: P combined once per patch, round once to cents, cost from unrounded parts; reboot_packages.csv is the tenth stage file; make check 806 OK (Trin).
DECISIONS: (1) internal installed/fixed names, from/to restored in `scored`: accept. (2) score-desc order and rank are the Phase 5 report: accept. (3) cost columns required: accept (fail fast). (4) no-costs note only when there is no default row: accept. (5) test speed (~0.9 s per whole-play test): ONE Phase 6 sweep over all farm tests (tiny tables, dedupe default runs, no src/cache change), not per phase. (6) Switch low note on formula-looking names in CSV output: accept, names are owner-supplied; state it in the guide's known limits, no escaping.
### Next Steps
1. Later reviews: S34-5.7, S34-6.6 (`bobp handoff morpheus <ID>`); Phase 5 must order by score desc, then node, source.
2. Cypher still owes the story deltas (ARCH sec 12 + UND-126 AC5 vector split).

---
## Sprint 34 Phase 5 review (S34-5.7) 2026-12-29
APPROVE (not committed; conductor commits `Phase 5:`). make check 837 OK after Smith's nit fixes.
DECISIONS: (1) sink `path` confinement (Switch low, pre-existing): BACKLOG (author-trusted, not data-driven). (2) optional-file 'no choices' note in notes.txt: SKIP, known gap, say so in the guide. (3) sql.py quoted-column fix and check.py declarations() split: accept.
### Next Steps
1. Remaining review: S34-6.6 (`bobp handoff morpheus <ID>`); Phase 6 includes the one farm-test speed sweep.
2. Cypher still owes the story deltas (ARCH sec 12 + UND-126 AC5 vector split).
