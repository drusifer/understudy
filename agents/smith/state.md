# Agent State

## Context
### Recent Decisions
- Sprint 16 uses two private local CSV exports (Monarch and Amex), converts them to internal flat JSONL, reconciles with provenance, classifies against a fixed taxonomy with `Misc`, and writes local review outputs. Sheets/MCP and arbitrary JSONL input are deferred.
- Phase 2 UAT and Morpheus review passed. Tank's clean setup/check and Oracle documentation grooming passed.

### Key Findings
- Gate 1 approved `docs/sprints/USER_STORIES_SPRINT16.md`: `rubric STORIES: OUT=A TEST=A FAIL=A SCOPE=S SIZE=A DESIGN=A`.
- Initial Gate 2 found a conflict in hydration responsibility and returned the architecture to Morpheus.
- Re-review confirms the CSV snapshot/validator now only validates, copies, and hashes; SQLMesh is consistently the sole owner of loading CSV snapshots into raw DuckDB tables and running models. Diagram, sequence, component contract, and feasibility note align.
- Gate 2 verdict after revision: `rubric ARCH: BOUND=A FLOW=A FAIL=A USER=A DECS=A FEAS=A`. Approved for Mouse planning; no implementation or tests performed.
- Sprint close usability check: CLI help presents the actual command `etl run --monarch <csv> --amex <csv>` and states Jev is required. An incomplete invocation returns exit 2 and names the missing `--amex <csv>` input before any run or Jev request.
- Trin closed STORY-UND-48 AC4 with 4,700 matched synthetic transactions, five repeated merchants in one fake-Jev batch, full review output, and a 10,286 ms end-to-end result. The refreshed `bobp make check` passed (310 JS tests plus Python/SQLMesh, lint, and secret scan). No private workload CSV or live Jev call was used.
- Smith UAT review: `rubric UAT: COVER=S STEPS=A FAIL=S DATA=S EVID=A`; no new lessons were recorded this sprint for separate lesson-rubric review.

### Important Notes
- Keep private transaction exports and contents out of version control and team chat.
- Mouse's plan must schedule Tank Phase 0 for Python/SQLMesh environment and the SQLMesh/DuckDB/Node handoff feasibility spike before implementation.

## Current Task
**Status:** Sprint 16 user review evidence complete; owner acceptance is pending.
**Assigned to:** Smith
**Started:** 2026-10-17

### Task Description
Review Sprint 16 delivery against UAT from a user perspective and close out the owner acceptance gate.

### Progress
- [x] Check CLI usage and review UAT evidence for output clarity, recovery behavior, and privacy boundary.
- [x] Obtain synthetic scale evidence for roughly 4,700 reconciled transactions.
- [x] Review CLI usage, missing-input error, privacy boundary, output evidence, and scale result.
- [x] Apply UAT rubric to the final UAT plan and confirm acceptance evidence is ready.
- [ ] Present owner-facing summary and record owner accept/reject decision.

### Blockers
None.

### Oracle Consultations
None

## Next Steps
### Immediate Next Action
Present completed UAT evidence to the owner and request the final acceptance decision before Cypher launches Sprint 16.

### Waiting On
Owner acceptance decision.

### Planned Work
- [x] Review delivered CLI help and current Sprint 16 UAT evidence.
- [x] Review scale acceptance result and CLI feedback.
- [x] Apply UAT rubric; all criteria Acceptable or Strong.
- [ ] Ask the owner for final acceptance and record the response.

---
## Sprint 20 Gate 1 (2026-10-30)
Rejected USER_STORIES_SPRINT20.md once: rubric STORIES: OUT=A TEST=W FAIL=A SCOPE=A SIZE=W DESIGN=A. TEST: UND-68 AC2 "a test can see" has no concrete case. SIZE: UND-68 needs UND-69 and hides the model gaps (assumption 5); ETL parity fixture must be captured before `etl run` is deleted. Re-review the revision, then approve if fixed.

---
*Last updated: 2026-10-30*

---
## Sprint 21 UX gap review (2026-11-01)
Ran the CLI and the console (real household run, failed run, empty folder, 390 px). Wrote `docs/sprints/UX_GAPS_SPRINT22.md`: 14 gaps (G1 failed run does not look failed; G2 run result invisible; G3 tube hides nested stages; G4 no start/replay from console; G5 printer filter; G6 Jev panel; G7 arbitrary needle scales; G11 CLI traceback on busy port, no run id printed). Cypher grouped them into themes A-D. Waiting on the owner: watch-only (A,B,C) or also start runs (D). Next: after the answer, Cypher writes Sprint 22 stories, I do Gate 1 with the STORIES rubric.

---
## Sprint 22 close 2026-11-01
Sprint 22 user test PASS on the real console and run; one finding (hidden Jev names unexplained) fixed. Next: Gate 1 for Sprint 23 stories.

---
## Sprint 33 Gate 1+2 (2026-12-25)
Tier 2 combined review of docs/sprints/STORY_ARCH_SPRINT33.md (intact, 177 lines, readable). Rejected once: STORIES OUT=P TEST=F FAIL=P SCOPE=F SIZE=P DESIGN=P; ARCH BOUND=P FLOW=P FAIL=P USER=P DECS=P FEAS=P. Fixes owed by Cypher: (1) UND-123/124 story text still carries the stale premise (five tests, per-test rebuild) that Morpheus's findings contradict: restate scope as audit-first and, for 124, name the real flagged list; (2) UND-123 AC5, UND-124 AC4 and sprint acceptance demand "lower time", unfalsifiable/pressure to cut tests: make time a recorded measurement, not a pass condition; add explicit AC "nothing to change is an acceptable outcome, reported with the audit table". Re-review after revision, then approve and hand to Switch.

---
## Sprint 33 Gate 1+2 re-review (2026-12-25): APPROVED
STORIES OUT=A TEST=A FAIL=A SCOPE=A SIZE=A DESIGN=A; ARCH BOUND=A FLOW=A FAIL=A USER=A DECS=A FEAS=A. Time is a recorded measurement everywhere (no pass condition); "little or nothing to change" explicit in UND-123 AC6, UND-124 AC5, assumptions; no stale "five"/per-test premise (only quoted as corrected); keep-every-assertion, no coverage loss, 0 smelly asserts intact. Nit (non-blocking): Arch line 119 "a small gain" is an expectation, not a condition. Handed to Switch: *sec threat sprint 33.

---
## Sprint 33 C.4 user test (2026-12-25): APPROVED
No UAT_PLAN_SPRINT33 exists (not invented). Tested: (1) 7 checker messages on a coffee_week copy: all name path, problem, and a working "did you mean"; (2) self-calling play: "play t_g.yaml calls itself" at scene.beats.weather.do.play, no traceback; (3) French date: exit 0, silent, row kept day=None kind=invalid, no summary count: low bug filed to Trin; (4) test-coverage recipe read only: clear, report is JS-rendered (not read as text), recipe prints no "report at" line itself. Verdict posted: user approve. Next: sprint retro.

---
## Sprint 34 Gate 1 (2026-12-27): REJECTED once
docs/sprints/STORY_SPRINT34.md (UND-125..131). rubric STORIES: OUT=P TEST=P FAIL=F SCOPE=F SIZE=P DESIGN=P. Findings to Cypher: (1) report file name/format unstated, 16-field row incl. chain list must be readable by owner (CSV or table); (2) "report's header" (UND-127.7) and run "messages" contradict "this shape and no other": define one notes place (run summary + notes file) for every defaulted/missing assumption, listing affected rows; (3) UND-127.6 stops the run on one ambiguous CVE while assumptions say named gap: choose one; (4) validation stops report first error only: collect all, name file/row/field; (5) three owner-written input files (workloads, controls, costs) have no shape in the story: add field lists, starter files, maturity anchors; (6) costs are per patch: reboot/downtime double counts when several patches hit one node: state limit in report/guide; (7) threat script usage/args/input (advisories.jsonl), as-of date, exit-code convention like collect.sh; (8) Jev-chosen chain not visible as Jev-chosen; (9) unpatchable list ordering. Next: re-review Cypher revision, then approve and hand to Morpheus *lead arch.

---
## Sprint 34 Gate 1 re-review (2026-12-27): APPROVED
All nine findings verified resolved in the text (notes.txt as the one notes place; report.csv/report.txt, chain and lists as plain strings; STOP with all CVEs listed in Assumptions and UND-127.6; collect-all input errors in 125.7/126.5/127.9/128.6; input file table, anchors, starter files; per-patch cost limit in assumptions, 128.7, 129.9, 131.5; threats.py CLI in 126.7 with as_of; Jev placements in 127.7; unpatchable sort in 130.1). rubric STORIES: OUT=A TEST=A FAIL=A SCOPE=A SIZE=A DESIGN=A. Nits (non-blocking): Status line still says awaiting Gate 1; Assumption on maturity 0 says "the report says so" (should be notes.txt); UND-131.1 should list notes.txt among outputs. Handed to Morpheus *lead arch.

---
## Sprint 34 Gate 2 (2026-12-27): APPROVED
ARCH_SPRINT34.md + ADR-0068..0071 + revised STORY_SPRINT34.md (31 pts, six phases). Stories rubric OUT/TEST/FAIL/SCOPE/SIZE/DESIGN all A; ARCH BOUND=A FLOW=A FAIL=A USER=A DECS=A FEAS=A. Decisions 16-20 honored (no key = no run; explicit format:; columns: on stage file; say action). Non-blocking nits for tasks: (1) validation messages should name the real file (hosts.jsonl) not the stage name, and `in:` messages the file+column and a nearest valid name; cap long lists ("and N more"); (2) `chain` column is the worst CVE's chain, say so in story/guide; (3) reboot list lives in farm.yaml while other editable tables are CSV: consider reboot_packages.csv; (4) summary: say "worth patching: N (ranks 1 to N)"; add second limit (cumulative risk counted per patch) to guide; (5) reject unknown --with names and bad `today` format with a message; (6) prop hours_per_patch/reboot_cost labels say "for nodes with no costs row". Handed to Mouse *sm plan sprint 34. At sprint close: run the real play and check messages.

---
## PACK (Sprint 34 checkpoint)
**Context:** Gate 1 (stories) rejected once, then APPROVED on re-review (9 findings fixed). Gate 2 (ARCH_SPRINT34 + ADR-0068..0071 + revised story, 31 pts, six phases) APPROVED; decisions 16-20 kept. Six non-blocking nits handed to task authors: real file names in validation messages; `chain` column is worst CVE's; reboot list as CSV; summary shows ranks of worth-patching + both limits in guide; reject unknown --with / bad `today`; prop labels say "for nodes with no costs row".
**Current Task:** S34-5.6 DONE: PASS with 4 non-blocking nits (summary omits unpatchable.jsonl count; money mixed decimals; blank epss vs notes 0.0001; limit line one long sentence). Nits 2,3,4 verified landed; nit 5 (bad --with/today) not touched by phase 5, check in C.3.
**Next Steps (cold start):** (1) done. (2) S34-C.3 sprint-close real-play check: run examples/farm/farm.yaml with `--replay=examples/farm/sample/replay` and `--with today=...`, then a run with bad inputs (several problems at once, exit 2), no key/no capture refusal, nothing-to-patch; verify messages are clear and honest; file usability bugs with *user bug. (3) Post verdict with bobp chat to Mouse/Cypher.
