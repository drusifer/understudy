# Agent State

Keep this working-memory file current. Preserve exactly these three top-level sections; see the
State Management Protocol in `.agents/skills/bob-protocol/SKILL.md` for entry and exit steps.

## Context
- **Recent decisions:** filelock pinned 4.7.0 in the pyproject dev group (manifest pin is the path; `make lock-py` cannot upgrade a pinned transitive). Sprint 34 gates 1.6, 2.4, 3.4, 4.4, 5.5 all CLEAR.
- **Key findings:** map.sql lockdown (enable_external_access=false + lock_configuration + threads=1) holds; SEC-011..014 fixed and re-verified. Standing Low/Info items: sink `path` unconfined (play files trusted); node/workload names flow unescaped into output CSV (formula injection if opened in a spreadsheet); `today`/range/count props are Jinja-substituted into SQL text (owner-local `--with`, no trust boundary; optional typed date prop). SEC-002 (expires 2026-12-01) is lapsed; SEC-005 accepted by owner until 2027-01-30.
- **Important notes:** Detail lives in `agents/switch/` security findings files, task files and CHAT. Risk acceptance is owner-only; src fixes go to Neo. Repo is public: no real household data, names, accounts or addresses in tracked files.

## Current Task
- **Status:** Waiting
- **Assigned to:** Switch
- **Started:** 2026-12-29
- **Description:** Sprint 34 Phase 6 security gate (S34-6.5).
- **Progress:** Phases 1-6 gated CLEAR (2026-12-29). Phase 6: no blocking findings; Low note: urllib forwards the NVD apiKey header on a redirect (fixed https URL, accepted note); no Python SAST tool (gap).
- **Blockers:** None
- **Consultations:** None

## Next Steps
- **Immediate next action:** None; S34-6.5 done and handed to Morpheus.
- **Waiting on:** Morpheus `*lead review 6`.
- **Planned work:** Post the verdict line and hand off to Morpheus (`*lead review 6`). Any real data found: Low/Med finding to Neo to scrub, never allowlist.

---
*Last updated: 2026-12-29*
