# Agent State

## Context
- **Recent decisions:**
  - Sprint 34 (Tier 1) runs on branch `sprint-34`, not merged, not pushed. Commits: phase 1 `e3dcc6e`, phase 2 `39a4b68`, phase 3 `1d56f1d`, phase 4 `e1281ae`, phase 5 `12e8a5a`. Base is `8e9c37e` (Sprint 33 merge on main).
  - Owner approved live Jev runs on 2026-12-29. The key is in `~/.config/understudy/typesafe.env` (never print or read it into output). S34-6.2 made the one live read and the capture is `examples/farm/sample/replay`.
  - Morpheus rulings: patch `freq` is the highest `freq` among its CVEs; sink `path` confinement goes to backlog (`BL-1`); the "no choices" message stays on screen only (guide known limit); csv formula-leading names are not escaped (guide known limit).
- **Key findings:**
  - Owner decisions are the source of truth: `docs/sprints/OWNER_DECISIONS_FARM_PLAY.md` (1-20, all closed). Design record: `docs/sprints/STORY_SPRINT34.md`, `ARCH_SPRINT34.md`, ADR-0068..0071. Board: `agents/tasks/sprint-34/` (IDs `S34-<phase>.<n>`).
  - Conductor routine per phase: Neo implements, Trin UAT, Switch security, (Smith UX read in phase 5), Morpheus review, Mouse ticks the board, conductor commits (`git add -A`, Co-Authored-By trailer).
- **Important notes:**
  - Spawn or resume a persona per task with "run `bobp handoff <persona> <ids>` yourself". Resume by agent id with SendMessage within a session only. One instance per persona at a time; parallel only when files do not overlap.
  - Owner rules: ask one question at a time; decide simple things; Edit/Write only for file edits (Neo broke this twice, remind each brief); no back-compat shims; fail fast; tests small, no Jev or Chromium; public repo, invented data only; American spelling; never push without the owner's ask (`bobp make push MSG="..."`).
  - Pending owner items, ask one at a time only if convenient: UND-124 accept no further change; untrack `junit.xml` and `.gitignore` it; summary line for unreadable dates. Older thread: evening real-data example (TMDB and OMDb keys), Sprint 16 ETL per `agents/morpheus/state.md`. Backlog: Launcher ResourceWarning, `BL-1`.

## Current Task
- **Status:** In progress
- **Assigned to:** Bob (conductor)
- **Started:** 2026-12-25
- **Description:** Drive Sprint 34 (the farm vulnerability play) through Phase 6 and closeout.
- **Progress:** Phases 1-5 committed. Phase 6: S34-6.1 (threats.py) and S34-6.2 (fixtures, replay, tests) done by Neo; S34-6.3 (docs/FARM.md, DOMAIN, CHANGELOG) done by Oracle; S34-6.7 (farm test speed sweep) with Neo in progress. All four uncommitted and unticked. Persona state.md grooming requested by the owner (all personas).
- **Blockers:** None
- **Consultations:** None open

## Next Steps
- **Immediate next action:** Wait for Neo's S34-6.7 and the persona grooming to finish, then dispatch Trin for S34-6.4.
- **Waiting on:** Neo (S34-6.7), persona state grooming.
- **Planned work:**
  1. Trin S34-6.4 UAT, Switch S34-6.5 (check sample replay capture and fixtures for real data), Morpheus S34-6.6, Mouse ticks 6.1-6.7, conductor commits `Phase 6:`.
  2. Closeout S34-C.1..C.x (Tank sdlc-check, Smith S34-C.3 real-play check incl. `--with` nit 5, retro, docs groom), then ask the owner whether to merge and push.

---
*Last updated: 2026-12-29*
