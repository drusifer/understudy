# Phase 4: check.py error branches, second half (UND-121b)

**Goal**: The remaining uncovered check.py error branches get tests that assert the path and message, taking check.py to 0 missed or an agreed unreachable list.

## Acceptance criteria

- UND-121 AC1, 6-8: message text and path asserted for each line; check.py at 0 missed or each remaining line listed with its attempted input.
- Gate tasks: unreachable list agreed with Morpheus; commit `Phase 4: ...`.

## Constraints

- No production file is edited. Use `subTest` with one message each where a line has several inputs.

## Dependencies

- Phase 3 committed.
