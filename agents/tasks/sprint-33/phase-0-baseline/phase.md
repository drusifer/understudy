# Phase 0: Baseline

**Goal**: The working tree becomes a known commit with a recorded baseline (tests, coverage, missed per file, slow and flagged tests).

## Acceptance criteria

- Numbers match 659 tests, 98%, 79 missed, or the difference is explained (sprint acceptance, baseline hazard).
- Nothing unrelated is swept in; no production file changes.

## Constraints

- Tracked generated `junit.xml` is not committed: `git checkout -- junit.xml` after every coverage run.

## Dependencies

- None.
