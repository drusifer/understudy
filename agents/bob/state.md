# Agent State

## Context
- **Recent decisions:**
  - Sprint 34 (Tier 1, the farm vulnerability play) is complete and committed on branch `sprint-34`, NOT merged, NOT pushed, NOT tagged. Head `b57e150`. Commits: phase 1 `e3dcc6e`, phase 2 `39a4b68`, phase 3 `1d56f1d`, phase 4 `e1281ae`, phase 5 `12e8a5a`, phase 6 `d2d1a52`, closeout `8141d4e`, launch decision `b57e150`. Base is `8e9c37e` (Sprint 33 merge on main).
  - All gates passed (Trin, Switch, Smith, Morpheus; check 850 tests, test-coverage 99%). Cypher posted the launch decision (launch-ready) in CHAT.
  - Owner approved live runs on 2026-12-29; key is in `~/.config/understudy/typesafe.env` (never print or read it). The one live read is captured in `examples/farm/sample/replay`.
  - Conductor decisions this session: bad `--with today=` is refused early with exit 2 (not exit 1); sink path confinement, urllib apiKey redirect, and Smith's D2 to D5 plus wording go to backlog `BL-1`..`BL-8` in `agents/tasks/backlog/`.
- **Key findings:**
  - Design record: `docs/sprints/OWNER_DECISIONS_FARM_PLAY.md`, `STORY_SPRINT34.md`, `ARCH_SPRINT34.md`, ADR-0068..0071; guide `docs/FARM.md`. Board: `agents/tasks/sprint-34/` (S34-C.6 Cypher launch is the only open task; its tick waits on the owner's answer).
  - Per-phase routine: Neo implements, Trin UAT, Switch security, Smith UX when output changes, Morpheus review, Mouse ticks, conductor commits with the Co-Authored-By trailer.
- **Important notes:**
  - Spawn or resume a persona per task with "run `bobp handoff <persona> <ids>` yourself". Resume by agent id with SendMessage only within a session (IDs do not survive /clear). One instance per persona at a time; parallel only when files do not overlap.
  - Owner rules: one question at a time; decide simple things; Edit/Write only for file edits (Neo broke this three times; repeat it in every Neo brief); no back-compat shims; fail fast; tests small, no Jev or Chromium; public repo, invented data only; American spelling; never push without the owner's ask (`bobp make push MSG="..."`).
  - All persona state.md files were groomed to the template on 2026-12-29. `bobp make test-coverage` rewrites tracked `junit.xml`; `git restore junit.xml` before committing.

## Current Task
- **Status:** Waiting
- **Assigned to:** Bob (conductor)
- **Started:** 2026-12-25
- **Description:** Sprint 34 launch: waiting for the owner's decisions on merge, push, tag and open questions.
- **Progress:** All 8 phases done and committed; working tree clean at `b57e150`; personas packed and groomed.
- **Blockers:** Owner decisions (below).
- **Consultations:** None open.

## Next Steps
- **Immediate next action:** After `/clear` and `/unpack`, ask the owner ONE question: merge `sprint-34` into `main`? (Pushing and tagging are separate questions, asked after.)
- **Waiting on:** Owner answers.
- **Planned work:**
  1. Ask one at a time: merge to main; push (only via `bobp make push MSG="..."`); tag; an ADR for the reboot-list choice (now only in ARCH_SPRINT34.md and docs/FARM.md); keep `junit.xml` tracked or untrack and `.gitignore` it.
  2. After the launch answer: Mouse ticks S34-C.6; Oracle runs `*ora report Sprint34` (resets CHAT.md, so only after the owner's launch).
  3. Older owner items, only if convenient: UND-124 accept no further change; summary line for unreadable dates; evening real-data example (TMDB and OMDb keys), Sprint 16 ETL per `agents/morpheus/state.md`; backlog BL-1..BL-8 and the Launcher ResourceWarning.

---
*Last updated: 2026-12-29*
