# Phase 2: Audit the household runs (UND-123)

**Goal**: Every test in the two household files is audited, and read-only per-test runs are shared where safe.

## Acceptance criteria

- UND-123 AC1: the audit table lists every test in `test_household.py` and `test_household_categorize.py`.
- UND-123 AC2-6: each file passes alone, one class, reverse class order and in the full suite; every assertion kept; times before and after recorded.
- Gate tasks: security pass confirms offline double, no `.understudy/` reads, empty pin file; commit `Phase 2: ...`.

## Constraints

- Only read-only per-test runs move onto `setUpClass` with `addClassCleanup`; changing tests keep their own run; none writes shared state. Nothing to move is accepted.

## Dependencies

- Phase 1 committed.
