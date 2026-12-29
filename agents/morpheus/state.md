# Agent State

Keep this working-memory file current. Preserve exactly these three top-level sections; see the
State Management Protocol in `.agents/skills/bob-protocol/SKILL.md` for entry and exit steps.

## Context
- **Recent decisions:** Sprint 34 (farm vulnerability play, branch sprint-34) design is in `docs/sprints/ARCH_SPRINT34.md` (formulas sec 6, chain sec 7, phases sec 10); ADR-0068..0071 Accepted; owner decisions in `docs/sprints/OWNER_DECISIONS_FARM_PLAY.md`. Phases 1-5 reviewed APPROVE. Phase 2: a patch's `freq` is the max freq over its CVEs; worst_cve/epss/chain stay the highest-EPSS CVE. Phase 3: the Jev-placed count is the `asked` rows counted in SQL, no new field. Phase 4: one Phase 6 sweep over all farm tests for speed (tiny tables, dedupe default runs, no src/cache change); formula-looking names in CSV output are not escaped, state it in the guide's known limits. Phase 5: sink `path` confinement goes to BACKLOG; the optional-file "no choices" note gap is skipped, say so in the guide.
- **Key findings:** Platform pieces: FW-1 `map.sql` + `map.debian_rank`, FW-2 explicit `format:` on written files (absent = jsonl), FW-3 declared `columns:` validation (names plain per SEC-011), FW-4 `say` action kind. Jev key/capture is required. S34-6.2 needs the owner's key and go-ahead for one live Jev read.
- **Important notes:** Phase 5 report must order by score desc, then node, source, and must not imply the epss column drives risk. Cypher still owes the story deltas (ARCH sec 12 plus UND-126 AC5 vector split: a bad vector fails the run naming CVE and value, exit 1). Untested, low: stale boundary (as_of = today - stale_days); a choices row with no threat row gets a chain but no likelihood row. Repo is public; keep real household data out of tracked files.

## Current Task
- **Status:** Waiting
- **Assigned to:** Morpheus
- **Started:** 2026-12-27
- **Description:** Review Sprint 34 Phase 6 (S34-6.6), then the Phase 6 commit decision.
- **Progress:** Phase 1 committed (e3dcc6e); Phases 2-5 reviewed APPROVE and committed per git log (Phase 5 is 12e8a5a). Phase 6 (docs, farm sample/threats script, speed sweep, live Jev run) is in the working tree, not yet reviewed.
- **Blockers:** None for the review; S34-6.2 live run needs the owner's go-ahead.
- **Consultations:** Switch low notes accepted (Phases 4, 5); Trin and Smith nits fixed in Phase 5.

## Next Steps
- **Immediate next action:** S34-6.6 reviewed APPROVE (2026-12-29; check 849 OK, FARM.md and anchors match, sweep stubs faithful). Switch low note (urllib forwards NVD apiKey on redirect) goes to BACKLOG via Mouse. Conductor commits `Phase 6:`; then closeout.
- **Waiting on:** Conductor commit; Mouse backlog add.
- **Planned work:** 1. Post the Phase 6 verdict and decide who commits `Phase 6:` (the conductor, as before). 2. Sprint 34 closeout: Tank sdlc-check, Oracle groom and ADR/lesson record, Cypher story deltas, retro. 3. Backlog: sink `path` confinement; categorize_merchant.yaml checked alone (StrictUndefined TypeError); stages_pair.py TypeError on None date.

---
*Last updated: 2026-12-29*
