# Oracle State

## Context
- Sprint 16 ships a local Monarch + Amex CSV workflow. Inputs are snapshotted and converted to internal flat JSONL, loaded by SQLMesh/DuckDB, reconciled deterministically, categorized through bounded Jev choices, and exported locally. Sheets/MCP and arbitrary JSONL inputs are out of scope.
- Phase 2 UAT and Morpheus review passed. No private CSV or live Jev call was used; synthetic fixture evidence and this limitation are recorded in `docs/sprints/UAT_PLAN_SPRINT16.md`.
- Morpheus corrected stale Sprint 16 architecture wording: runtime approval/probe completed, actual CLI command shape, no resume support, and current accepted decisions. ADR-0037 consequences now reflect implementation and acceptance.
- Tank completed Sprint 16 close SDLC check: distclean, locked install, full check, repeated install; all passed. `docs/SDLC.md` Last verified records the result.
- `rg --hidden --glob '*.md' '^<!-- RUBRIC-START'` found rubric blocks only in `agents/templates/`; `git diff --check` passed.
- Groom rubric verdicts: `rubric SDLC: TRUE=A WHOLE=A CLEAN=A CLASS=A CHECK=A GAPS=A`; `rubric DECISION: WHY=A OPTS=A CONS=A STATE=A`; architecture review `rubric ARCH: BOUND=A FLOW=A FAIL=A USER=A DECS=A FEAS=A`.
- Chat report must run after Cypher's launch so it includes Smith acceptance and retrospectives. C.2 is groomed but remains open until that report is archived.

## Current Task
**Status:** Sprint 16 documentation groom complete; waiting for Smith owner acceptance before retrospectives, launch, and final chat archive.

### Progress
- [x] Align architecture, ADR-0037, UAT, task board, and SDLC verification record with implementation.
- [x] Apply SDLC and DECISION artifact rubrics; no Weak findings.
- [x] Confirm no rubric blocks outside templates and no whitespace errors.
- [ ] After Cypher launch, run `bobp chat-report --moniker SPRINT_16 --summary "..."` and verify the archive/pointer result.

## Next Steps
1. Smith presents the synthetic UAT evidence and scope limits to the owner; record acceptance or requested changes in CHAT and task board.
2. After owner acceptance, collect persona retrospectives and backlog notes; hand back to Cypher for launch.
3. After launch, run the Sprint 16 chat report command and verify it created the archive and reset pointer; mark C.2 complete.

---
## Sprint 22 close 2026-11-01
4 lessons added; PRD/ARCH/USER_GUIDE/CHANGELOG/ADR-0049 groomed. Chat archive not run (owner's call).

---
## Sprint 33 groom (C.3) 2026-12-25
Done: CHANGELOG Sprint 33 entry; BACKLOG section (closeout s4 + two open owner questions); ADR-0065 (English dates), 0066 (no serve_forever seam), 0067 (decided.json); 3 lessons in agents/oracle/lessons.md. No stale `decided()`/`import-contexts` mentions in docs/README (SDLC.md already current; Tank's).
Not done: `bobp chat-report --moniker SPRINT33` deliberately NOT run: Smith's sprint test, launch and the 2.4/2.5 reviews are still ahead, and the report resets CHAT.md. Run it after launch.
Next: after Smith *user test and Cypher launch, run chat-report SPRINT33; mark C.3 done via Mouse.
