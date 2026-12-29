# Phase 1: Patches (FW-1, FW-3, UND-125)

**Goal**: The play lists patches (one source package on one node, upgraded to the highest fix it needs), and a bad input row is refused before the run starts with every problem listed.

## Acceptance criteria

- FW-1: `map.sql` and `map.debian_rank` work as in ARCH section 3; file access is shut and a test proves it; python-debian is locked with `pyproject.toml` and `uv.lock` committed together.
- FW-3: a stage file's `columns:` (type, required, unique, min, max, in, values, default; no `pattern`, removed by the owner) is read, converted and checked for every row of every file; all problems are printed together, one `understudy:` line each, exit 2, nothing written; a file with no `columns:` reads exactly as today; `check` refuses a bad declaration with the nearest valid name. Messages name the real file (`hosts.jsonl`), line and field, never the stage name; an `in:` message names the file and column and the nearest valid value; a long list is capped with "and N more".
- UND-125 AC1-8: patches by (node, source) with `from`, `to`, `cves_fixed`; Debian order by `map.debian_rank`; advisories for a package no node has are ignored; a host row missing source or version is refused with the others; `advisories.py` no longer writes `urgency`.
- The play writes patches to the interim `patches.jsonl` (replaced in phase 5).
- Gate tasks: `bobp make check` green; commit `Phase 1: ...`.

## Constraints

- Tests small and invented-data only (sprint rules). Existing plays are unaffected by `columns:` (no `columns:` reads as today).
- Neo adds the dependency in S34-1.1 (SDLC section 4, Routine change); Tank verifies the lock and the scan in S34-1.2, so no Phase 0 environment bootstrap is needed.

## Dependencies

- Phase 0 (SDLC present). FW-1 and FW-3 before UND-125.
