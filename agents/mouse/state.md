# Mouse State

## PACKED CHECKPOINT (2026-12-29; supersedes everything below)
### Context
- Sprint 34 (farm vulnerability play, Tier 1, 31 pts, branch sprint-34). Board: `agents/tasks/sprint-34/` (42 tasks, IDs `S34-<phase>.<n>`, `S34-C.1..6`), index `task.md`. Plan approved by Morpheus with five fixes, all applied. Owner removed the declared-columns `pattern` key (ReDoS hang); vector shape is checked in a `map.sql` beat in S34-2.1. ARCH_SPRINT34 s3/s5 and STORY UND-126 AC5 still mention `pattern` (Morpheus/Cypher to fix).
- Phase 1 committed as e3dcc6e on sprint-34; S34-1.1..1.7 ticked on the board.
- Backlog: pre-existing `ResourceWarning` from unclosed pipes in `Launcher.start` (`src/dashboard/runs.py:191`), seen in `tests/python/test_launcher.py`, recorded in `docs/BACKLOG.md` ("Found during Sprint 34"); not Sprint 34 work.
### Current Task
- Board upkeep: Phase 1 done. Phase 2 done 2026-12-29: S34-2.1..2.5 ticked (Neo, Trin PASS, Switch clear, Morpheus APPROVE); commit `Phase 2:` is the conductor's. Freq decision: Phase 3 uses `freq` as is; stale-boundary test (and freq edge cases) added as a bullet in S34-6.2. Phase 3 (S34-3.1..3.5) is next.
- 2026-12-29 update: Phases 3 and 4 done (S34-4.1..4.5 ticked; Phase 4 commit is the conductor's). New task S34-6.7 (Neo, farm test speed sweep, between 6.3 and 6.4). S34-6.3 limits add unescaped node/package names (formula risk); S34-5.3 orders by score desc, node, source. Phase 5 (S34-5.1..5.7) is next; at its close flag the TYPESAFE_API_KEY need for S34-6.2.
### Next Steps (cold start)
1. Read this file, `agents/CHAT.md` tail, `bobp tasks`.
2. Phase 2: conductor runs `bobp handoff neo S34-2.1 S34-2.2`, then Trin 2.3, Switch 2.4, Morpheus 2.5 (commit `Phase 2:`); tick tasks as gates report.
3. At the close of Phase 5 ask the owner for `TYPESAFE_API_KEY` and a go-ahead for one live Jev read: S34-6.2 (sample replay capture) is blocked without them.
4. S34-1.3 is already done; no split needed. Mouse closeout tasks: S34-C.5 retro (note whether UND-126b slipped).

## Earlier (2026-12-27, Sprint 34 planned)
- Sprint 34 (farm vulnerability play, Tier 1, 31 pts) registered: `agents/tasks/sprint-34/` phases 0-7 (SDLC, patches, threats-unpatchable, chain-controls, scoring, report, finish, closeout), IDs `S34-<phase>.<n>`, `S34-C.1..C.6`; root `task.md` index points at sprint-34. All 42 tasks validated with `bobp handoff`. Smith's six nits are acceptance lines (map in `sprint.md`). Nothing ticked. Handoff posted to Morpheus for plan review (PLAN rubric).
- 2026-12-27 plan review APPROVED with 5 fixes applied to S34-2.1, 4.2, 4.5, 5.1, 6.2 (and phase.md of 2, 4, 6); P1 untouched. Mouse duties: (a) at close of Phase 5 flag to the owner that S34-6.2 needs TYPESAFE_API_KEY and a go-ahead for one live Jev read; (b) S34-1.3 stays one task: split it only if Neo needs a third round after validator tests pass.
- 2026-12-27 owner ruling: declared-columns `pattern` removed (ReDoS hang). Task files S34-1.3, 1.6, phase-1/2 phase.md updated; S34-2.1 carries the map.sql vector-shape check. ARCH_SPRINT34 s3/s5 and STORY UND-126 AC5 still mention `pattern` (Morpheus/Cypher to fix). BACKLOG: Launcher.start ResourceWarning added.
- (Answered) Open for Morpheus: reboot list as CSV (nit 3), `format:` default, FW-3 size (5 pts, one task), `--with` rejection scope, replay capture needs one live Jev read (key). Next after approval: `bobp handoff neo S34-1.1`.

## Latest (2026-12-25, Sprint 33 retro done; supersedes older sections below)
- C.5 done: `docs/sprints/RETRO_SPRINT33.md` written; silent-unreadable-date bug added to `docs/BACKLOG.md` (Sprint 33 section). Open owner questions: UND-124 yes/no, `junit.xml` untrack, silent-date decision. Tasks 2.4/2.5 (Phase 2 Switch/Morpheus) still unticked. Next: Cypher launches Sprint 33 closeout; Makefile `test-coverage` change still uncommitted.

## Earlier (2026-12-25, Sprint 33 Phase 4 update)
- Phase 4 (`agents/tasks/sprint-33/phase-4-check-second-half/`) updated per `docs/sprints/DESIGN_SPRINT33_CHECK_SEAMS.md`: 4.1 (lines 271, 274, 282, 284) and 4.2 (331-332, 340-341, 347-348, 360-361, 374) are small `Workspace.edit` tests; new 4.6 (self-call RecursionError fix in `loader.unused_variables`, test first) and 4.7 (delete dead `on_empty` branch and `ON_EMPTY`), both Neo. Chain: 4.1, 4.2, 4.6, 4.7, then gates 4.3 Trin, 4.4 Switch (reviews the two src changes), 4.5 Morpheus (one `Phase 4:` commit listing both src changes). Nothing ticked.
- Next: Neo runs `bobp handoff neo 4.1 4.2 4.6 4.7`; Mouse ticks tasks as gates report.

## Context
- Sprint 16 is a Tier 1 sprint on branch `sprint-16` for a local Monarch + Amex CSV workflow, approximately 4,700 reconciled transactions. Sheets/MCP is deferred; private transaction files must stay out of git and chat.
- Approved stories: `docs/sprints/USER_STORIES_SPRINT16.md`. Approved architecture: `docs/sprints/ARCH_SPRINT16.md`. Decision proposal: ADR-0037 in `docs/DECISIONS.md`.
- SQLMesh + DuckDB is the approved transformation stack. CPython 3.12.15, uv 0.13.0, SQLMesh 0.236.3, Python DuckDB 1.5.6, and Node `@duckdb/node-api` 1.5.6-r.1 are pinned. Tank completed clean install/check, repeated install, and the synthetic sequential shared-database handoff probe (`agents/tank/phase0_sprint16.md`). No personal CSVs were read.
- The sprint task board is the single source of truth in root `task.md`; sprint history is in `agents/mouse/sprint_log.md`.

## Current Task
- Status: Sprint 16 active in closeout. Phases 0–2 passed; Tank, Oracle, Smith, retro, and Cypher closeout tasks remain.
### Progress
- [x] Read Mouse instructions/state, recent CHAT, stories, approved architecture, SDLC, and task template.
- [x] Drafted bounded Phase 0/1/2 work and closeout tasks in `task.md`.
- [x] Recorded Sprint 16 in `agents/mouse/sprint_log.md`.
- [x] Post phase marker and hand off to Morpheus for Step 3a review.
- [x] Record Morpheus plan approval and activate Phase 0 in `task.md`.
- [x] Confirm Stage 0 verification wording is inspection-based, with no bare shell command.
- [x] Mark Tank Task 0.1 complete as a documentation-backed feasibility review only; recorded that the sequential shared-database handoff remains unprobed until approval.
- [x] Record owner/Tank approval and Tank's passing Phase 0 setup/probe.
- [x] Mark Task 0.3 complete and activate Phase 1 after the technical gate passed.
- [x] Coordinate Phase 0–2 implementation, Trin UAT, and Morpheus reviews. Phase 2 UAT 309 JS tests, category SQL model fixture, lint, and Morpheus review passed; no private CSV/live Jev used.
- [ ] Coordinate closeout: Tank clean install/check, Oracle grooming/archive, Smith owner acceptance, retrospectives, Cypher launch.
- Self-check: `rubric PLAN: SIZE=A GATE=S VERIF=A ALIGN=S OWNER=S`. Each implementation phase has 3 tasks; Phase 0 is Tank-owned and blocks Neo until both approvals plus setup; closeout includes Tank `sdlc-check`; tasks trace to story IDs/ADR and assign specialist owners.
- No tests run; this is planning work.
- Working tree includes existing planning artifacts and shared-agent changes; do not sweep unrelated changes into a commit.

## Next Steps
1. Post the sprint-close phase marker and mark Phase 2 Tasks 2.2/2.3 complete in `task.md` (done in this checkpoint).
2. Tank runs the required clean setup and `bobp make check`, updating `docs/SDLC.md` only if verification discovers drift.
3. Oracle grooms docs and archives Sprint 16 chat; Smith completes the owner-facing acceptance gate; record team retrospectives and backlog items.
4. Cypher announces launch only after all gates are complete; never push, merge, or tag without the owner asking.

---
## Sprint 22 close 2026-11-01
Sprint 22 closed: 7 phases + closeout. Backlog in docs/BACKLOG.md. Next: plan Sprint 23 from OLD_VERSION_PARITY.md when the owner says.

---
## Sprint 28 planned 2026-11-04
### Context
- Sprint 28 is "plays": the new model the owner shaped in conversation (decisions 19 to 41 in `docs/sprints/OWNER_DECISIONS_SPRINT22.md`), plus the docs update. Diagrams and stepping move to Sprint 29. No back-compat (decision 41).
- Plan `docs/sprints/STORY_ARCH_SPRINT28.md` (UND-105..110, about 21 points): Smith approved after one revision, Switch design quick pass, Morpheus approved `task.md` (PLAN all A).
- Slip: I ticked the task.md status line with `sed` and appended decisions 19 to 41 with shell `printf >>`. The owner rule is Edit/Write only; use Edit for every later change.
### Current Task
Status: planning complete; execution not started.
### Next Steps
1. Trin Task 1.1: save the `main` baseline (fixtures with the Jev double; replay of the newest sample run, or ask the owner before a live sample run) to `build/baseline-sprint28/`.
2. Neo Phase 1 Task 1.2: package rename `src/sketch` to `src/play`.
3. No open owner questions. 2026-11-05: decision 42 (the stage is the play's interface: props, pieces read, pieces written; running a play = providing its stage; `outputs:`, pairs and `unpair` go) revised UND-107 and Phase 4 (now L3); Smith, Switch and Morpheus re-approved.

---
## Sprint 33 planned 2026-12-25
### Context
- Tier 2 test-quality sprint on `sprint-33`; plan `docs/sprints/STORY_ARCH_SPRINT33.md` (UND-121..124). Legacy board `task.md` replaced in place (Sprint 32 in git history, `73d0706`). Phases 0-5 + closeout; each coding phase Neo -> Trin -> Switch -> Morpheus, one commit per phase.
- Switch's evidence request (loopback/temp-dir only for new server tests) is Task 5.3. UND-124 stops and asks Smith/Cypher if flagged tests differ from the expected three.
### Current Task
Status: plan posted for Morpheus review; no code run.
### Next Steps
1. Morpheus reviews plan; then Neo Task 0.3 (baseline commit from a fresh `bobp make test-coverage`).
2. Use `bobp handoff neo <Task IDs>` for briefs.

### Board migrated 2026-12-25
- Sprint 33 board moved from legacy `task.md` to folder mode: `agents/tasks/sprint-33/` (sprint.md, `phase-0-baseline` to `phase-6-closeout`, one file per task). Root `task.md` is now the index with the `bobp-board` fence. Legacy copy archived byte-identical at `docs/sprints/TASK_sprint-33.md`.
- `bobp handoff` needs one owner per task, so the multi-owner gate tasks were split by persona. Mapping: old 0.4 (Trin, Morpheus) -> 0.5 Trin (done) and 0.4 Morpheus (open); each phase gate N.3 (Trin, Switch, Morpheus) -> N.3 Trin, N.4 Switch, N.5 Morpheus for phases 1-5 (phase 5 gate: 5.3 Trin, 5.4 Switch evidence, 5.5 Morpheus); C.2 (Neo, Trin) -> C.2 Neo and C.2a Trin. Closeout phase folder is `phase-6-closeout`.
- Fixed `docs/sprints/STORY_ARCH_SPRINT33.md` baseline line to the 45 targeted lines (check 24, server 10, sql 3, file 4, machine_runner 4).
- Open: Morpheus plan review and Task 0.4 review. Use `bobp tasks` for status; `bobp handoff neo 1.1`, `bobp handoff morpheus 0.4`.

### Sprint 34 Phase 3 closed 2026-12-29
- S34-3.1 to 3.5 checked done (Neo, Trin PASS, Switch clear, Morpheus APPROVE; make check 790 OK). Conductor commits `Phase 3:`.
- Carried to Phase 6: S34-6.2 (Jev-placed count from `asked` rows/notes, no new field; optional choices-row-without-threat test); S34-6.5 (Switch reads replay capture for real data before commit).
- Next: Neo S34-4.1 (Phase 4 scoring) via `bobp handoff neo 4.1` after the commit.

### Sprint 34 Phase 5 closed 2026-12-29
- S34-5.1 to 5.7 checked done (Neo, Trin PASS, Switch clear, Smith PASS, Morpheus APPROVE; check green 837). Conductor commits `Phase 5:`.
- Carried: S34-6.3 gains the screen-only `no choices` message limit; S34-C.3 gains Smith nit 5 (unknown `--with` names, bad `today`); backlog `BL-1` (sink `path` not confined to run folder, check rule, from Switch).
- Next: Neo S34-6.1 via `bobp handoff neo 6.1`. S34-6.2 makes the one live Jev read (owner approved the key); stop and report if the key is missing.
