# Phase 5: The other four files (UND-121c)

**Goal**: `machine_runner.py`, `sql.py`, `sources/file.py` and the dashboard `server.py` get tests that assert visible results for their uncovered lines.

## Acceptance criteria

- UND-121 AC2, 3, 5-8: machine_runner, sql and sources/file at 0 missed; server at target or an unreachable list agreed with Morpheus.
- UND-121 AC4: server tests assert status and body.
- Gate tasks: Switch confirms with evidence that the new dashboard server tests bind loopback only, use port 0 and temp directories, and read nothing under `.understudy/` (requested at the design gate); commit `Phase 5: ...`.

## Constraints

- Tests first; assert visible results. No production file is edited. Server tests use a real server on port 0 in a thread, a urllib client and temp directories only.

## Dependencies

- Phase 4 committed.
