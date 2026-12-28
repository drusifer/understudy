# Phase 5: The report (FW-2, FW-4, UND-129)

**Goal**: The play writes `report.csv`, `report.txt`, `notes.txt` and `unpatchable.jsonl` in declared formats and prints a run summary with a `say` action.

## Acceptance criteria

- FW-2: a written stage file declares `format: csv`, `text` or `jsonl` (never inferred from the name); `columns:` is the ordered name list for `csv` and `text` and is refused with `jsonl`; `csv` has a header, quotes where needed, null as an empty cell, `true`/`false`; `text` is an aligned table with header and dashed rule, trailing spaces trimmed; no rows gives the header only; `check` refuses a missing or unknown `format`.
- FW-4: `do: { say: <piece> }` prints each field of a one-row piece as `name: value` (underscores shown as spaces) after the beat lines and before `wrote` and `outcome`; the lines are kept in `summary.json` (text, counts, dates only); `check` refuses an unknown piece.
- UND-129 AC1-9: 16 fields in order and no others; rank by `score` descending with ties by node then source and byte-identical files on two runs; `worst_cve` rule; `cumulative_risk_removed`; `break_even` true on score above zero; no stopping rule; a nothing-to-patch run writes the header only, prints `result: nothing to patch` and ends with outcome `nothing_to_patch`; a failed run publishes no report.
- Smith nit 2: the `chain` column is the worst CVE's chain, and `farm.yaml` says so.
- Smith nit 4: the summary line reads `worth patching (score above zero): N (ranks 1 to N)`; the second known limit (cumulative risk counted per patch) is in the `limit` summary line or its guide pointer.
- The interim `patches.jsonl` and the interim notes piece are replaced by the declared outputs.
- Gate tasks: `bobp make check` green; commit `Phase 5: ...`.

## Constraints

- Platform work (FW-2, FW-4) is general: nothing in `src/play` knows about patches, CVEs or nodes. Existing plays keep running.
- Tests small; only one test runs a play twice to compare bytes; no Jev, no Chromium.

## Dependencies

- Phase 4 committed.
