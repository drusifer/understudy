# Phase 3: check.py error branches, first half (UND-121a)

**Goal**: The first group of uncovered check.py error branches get tests that assert the path and the sentence a person would see.

## Acceptance criteria

- UND-121 AC1, 6-8: each listed line is covered by a test asserting path and message text, or is proposed as unreachable with the loader error or attempted input recorded.
- Gate tasks: check.py missed lines listed before and after; commit `Phase 3: ...`.

## Constraints

- Tests first, in `test_sketch_check.py` (`CheckTests`). No production file is edited.

## Dependencies

- Phase 2 committed.
