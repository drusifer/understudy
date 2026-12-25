# Phase 1: Measure and audit (UND-122, UND-124)

**Goal**: The two slowest tests are explained with numbers, and the flagged taxonomy and pins tests are audited and share setup only where safe.

## Acceptance criteria

- UND-122 AC1-5: numbers recorded; both slow tests keep every assertion.
- UND-124 AC1-5: audit table, before/after times, a per-case failure still reports the others.
- Gate tasks: assertions diffed, no coverage loss, tests pass alone and reordered, no production file edited, commit `Phase 1: ...`.

## Constraints

- No code change unless the cause is in tests or helpers. If the flagged set is not the expected three, stop and tell Smith and Cypher through Mouse.

## Dependencies

- Phase 0 committed.
