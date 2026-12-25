# Phase 4: check.py error branches, second half (UND-121b)

**Goal**: The remaining uncovered check.py error branches get tests that assert the path and message, taking check.py to 0 missed or an agreed unreachable list.

## Acceptance criteria

- UND-121 AC1, 6-8: message text and path asserted for each line; check.py at 0 missed (289-290 closed by 4.6, 311 removed by 4.7).
- Gate tasks: Switch reviews the two src/ changes; commit `Phase 4: ...`.

## Constraints

- Tests 4.1, 4.2 edit no production file: small `Workspace.edit` tests, one message each (design: `docs/sprints/DESIGN_SPRINT33_CHECK_SEAMS.md`).
- Owner-approved src/ changes, only these two: 4.6 (self-call RecursionError fix in `loader.unused_variables`, test first) and 4.7 (delete dead `on_empty` branch and `ON_EMPTY`). One `Phase 4:` commit whose message lists both src changes.

## Dependencies

- Phase 3 committed.
