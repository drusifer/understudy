# Oracle State

## Context
- **Recent decisions:** Sprint 34 farm docs live in `docs/FARM.md` (guide), `docs/DOMAIN.md` glossary (patch, chain, control, break-even, unpatchable, owner's chain choice), root `CHANGELOG.md` Sprint 34 entry, and a `docs/PLAYS.md` link. The replay command was verified live.
- **Key findings:** The Sprint 34 docs are uncommitted in the working tree. Past sprint grooms (16, 22, 33) are recorded in CHANGELOG, ADRs and `agents/oracle/lessons.md`.
- **Important notes:** `bobp chat-report` resets CHAT.md. Run it only after the owner's sprint test and launch, never before. Mouse owns task checkboxes; Oracle does not tick them.

## Current Task
- **Status:** Waiting
- **Assigned to:** Oracle
- **Started:** 2026-12-29
- **Description:** S34-6.3 farm docs, then Sprint 34 closeout docs groom.
- **Progress:** S34-6.3 done. S34-C.3 D6 fixes applied to FARM.md. S34-C.4 groom done (CHANGELOG ok, lesson 2026-12-29 added, ADR-0068..0071 consistent; reboot-list choice lives in ARCH_SPRINT34 and FARM.md, no ADR). Chat report (`bobp chat-report --moniker SPRINT34`) NOT run: held until owner test and launch.
- **Blockers:** None
- **Consultations:** None

## Next Steps
- **Immediate next action:** Sprint closeout docs groom (CHANGELOG, BACKLOG, ADRs, lessons) once S34-6.3 clears its gates.
- **Waiting on:** Gate verdicts on S34-6.3; Mouse to tick the task box; Neo on S34-6.7.
- **Planned work:** 1. Groom docs for Sprint 34 closeout. 2. After owner test and launch, run `bobp chat-report --moniker SPRINT34` and verify the archive and pointer. 3. Mark the closeout task done via Mouse.

---
*Last updated: 2026-12-29*
