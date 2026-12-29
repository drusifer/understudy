# Sprint log

## Sprint 1 — MVP first run (branch sprint-1, started 2026-10-15)
Phases: 0 Tank make targets | 1 vocabulary | 2 CLI+key | 3 part/check | 4 run loop |
5 process target + CLI example | 6 page target + web example | 7 ADAPTERS.md | close.
Board: task.md.

## Sprint 2 — HTTP target + hookless pages (branch sprint-2, started 2026-10-15)
Phases: 1 groundwork (stall, fields, response, showing, program.mjs) | 2 http + example | 3 aria page target | 4 generic page app + web example | 5 docs | close. No Tank Phase 0.

## Sprint 3 — one sketch file + MCP target (branch sprint-3, started 2026-10-15)
Phases: 1 sketch loader + examples converted | 2 local MCP target, generic MCP app, Jev-chosen args, box office | 3 remote MCP over HTTP + Tank test-live | 4 docs | close (DEF-09). 15 pts. No Tank Phase 0 (ordinary deps). One plan revision.

## Sprint 4 — watch the understudy live (branch sprint-4, started 2026-10-15)
Phases: 1 event-stream log | 2 graph layout + watch server | 3 live page + run --watch (+ Tank eslint block) | 4 pause/step | 5 replay | 6 docs | close. 16 pts. No Tank Phase 0.

## Sprint 5 - A decision engine (planned 2026-10-16)
Branch sprint-5 from 51fa684. 29 pts, 7 phases: 1 several servers (UND-20); 2 evening servers (UND-18/19);
3 rows+gates (UND-21); 4 scores+shortlist (UND-22); 5 Jev Score+inputs+pick (UND-23/24); 6 walk away (UND-25);
7 example+docs+test-live (UND-26, Tank 7.2). Close: Tank sdlc-check, Oracle groom, Smith test, retro, launch.

## Sprint 6 - The dashboard (planned 2026-10-16)
Branch sprint-6 from 965bade. 25 pts, 7 phases: 1 switch/when; 2 server+rack; 3 play/stop; 4 controls page;
5 tube+printer; 6 access panels+save+factory; 7 docs+browser tests. Close as usual.

## Sprint 16 — Staged Local ETL with Jev-Guided Categories (planned 2026-10-17)
Branch `sprint-16`, 18 pts, Tier 1. Phase 0: Tank feasibility review and Python mechanism approval; setup only after approval, before Neo work. Phase 1: local CSV validation/snapshot and SQLMesh reconciliation; Phase 2: Jev taxonomy/map, final models, and review output. Sheets/MCP deferred; private CSVs excluded. Close includes Tank `sdlc-check`, Oracle groom, Smith UAT, retros, Cypher launch. Board: `task.md`.

Plan approved by Morpheus (`PLAN: SIZE=A GATE=S VERIF=A ALIGN=S OWNER=S`). Phase 0 mechanism approved by owner and Tank; pinned CPython/uv, SQLMesh, and matching DuckDB clients installed cleanly. `bobp make distclean`, fresh `install`, `check`, second `install`, and synthetic sequential SQLMesh/Node/Python handoff probe passed. Phase 1 is active; private CSVs were not read.

## Sprint 23 — household numbers you can trust + the run's story (branch sprint-23, started 2026-11-02)
Phases: 1 transfers from the owner's categories (UND-89) | 2 income/expenses per account (UND-90) | 3 review.jsonl (UND-91) | 4 pinned categories (UND-92) | 5 event stream (UND-81) | close. Board: task.md.

## Sprint 24 — what the money goes on, typed inputs, the statechart (branch sprint-24, started 2026-11-02)
Phases: 1 card payments are transfers (UND-93) | 2 spending.jsonl (UND-94) | 3 console spending list (UND-95) | 4 inputs declared (UND-87a) | 5 typed controls (UND-87b) | 6 chart layout (UND-82a) | 7 chart drawn (UND-82b) | close. Board: task.md.

## Sprint 25 — the tool fixes the categories, payments know what they paid for (branch sprint-25, from sprint-24, started 2026-11-03)
Phases: 1 clean list (UND-96) | 2 Jev categorizes every merchant (UND-97) | 3 kinds from links and categories + crosswalk (UND-98) | 4 allocation stages (UND-99a) | 5 payments.jsonl (UND-99b) | 6 spending from the tool's categories (UND-100) | close. Board: task.md.

## Sprint 28 — plays (branch sprint-28, from main 9be83be, started 2026-11-04)
Phases: 1 baseline + package rename | 2 play file shape (UND-105, 106) | 3 Jev is a beat (UND-106 AC2) | 4 calls pass pieces and props (UND-107) | 5 role names, identical outputs (UND-108) | 6 console and events (UND-109) | 7 docs (UND-110) | close. Board: task.md. Plan: docs/sprints/STORY_ARCH_SPRINT28.md.

## Sprint 33 — test quality (branch sprint-33, started 2026-12-25)
Phases: 0 baseline commit | 1 measure and audit (UND-122, 124) | 2 household runs audit (UND-123) | 3 check.py first half (UND-121a) | 4 check.py second half (UND-121b) | 5 machine_runner, sql, file source, server (UND-121c) | close. Board: task.md. Plan: docs/sprints/STORY_ARCH_SPRINT33.md. Self-check: rubric PLAN: SIZE=A GATE=S VERIF=A ALIGN=S OWNER=S.
2026-12-25: board migrated to folder mode (`agents/tasks/sprint-33/`, phases 0-6, gate tasks split one owner each so `bobp handoff` works); legacy copy at `docs/sprints/TASK_sprint-33.md`.

## Sprint 34 — the farm vulnerability play (branch sprint-34, planned 2026-12-27)
Phases: 0 SDLC | 1 patches (FW-1, FW-3, UND-125) | 2 threat join and unpatchable (UND-126a, UND-130) | 3 chain and controls (UND-127, two tasks) | 4 scoring (UND-128, two tasks) | 5 report (FW-2, FW-4, UND-129) | 6 fetch script and finish (UND-126b, UND-131) | 7 closeout. Board: task.md, `agents/tasks/sprint-34/`. Plan: docs/sprints/STORY_SPRINT34.md, ARCH_SPRINT34.md. Gates per phase: Trin, Switch, Morpheus (Smith in phase 5), commit `Phase N:`. Tank verifies the python-debian lock in S34-1.2.

### Sprint 34 retro (2026-12-29, S34-C.5)
Delivered: patches, threat join, chain rules and controls, scoring, report, fetch script and fixtures, farm guide (UND-125 to UND-131). UND-126b did NOT slip: the fetch script and offline fixtures landed in Phase 6 as planned. Phase 6.2 ran the one live Jev read with no delay.
Went well: phase-sized gates (Trin, Switch, Morpheus, Smith in Phase 5) caught defects early; closeout user test found a real defect (bad `today`) before launch; the owner's key arrived mid-sprint, so S34-6.2 ran without waiting.
Did not go well:
- Neo broke the Edit/Write-only rule three times (shell rewrites of files). Caught in review each time; reminder goes to Neo's brief and Bob.
- A rate limit paused Phase 5 once; work resumed with no scope change.
- Phase 2 bad-`today` test gap: the test checked exit code and a value substring, which raw DuckDB error text also satisfied, so a late SQL error passed. Fixed in C.3 (test pins the exact line). Lesson: pin the whole message, not a substring.
- The owner ruling that removed the `pattern` key left ARCH FW-3 and UND-126 AC5 (CVSS vector check) needing another route; found late in S34-1.5 UAT.
Carry-over: backlog BL-1 (sink path confinement), BL-2 (NVD key on redirect), BL-3 to BL-7 (Smith C.3 wording and the wasted Jev call, BL-4 is L2). All Neo; none block launch. C.2/C.3 tick on Trin's re-verification PASS.
