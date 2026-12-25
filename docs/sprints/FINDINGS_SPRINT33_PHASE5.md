# Sprint 33 Phase 5 (tasks 5.1, 5.2): findings

Tests only; no production change. Lint clean; full suite 688 tests OK.

## New tests

- `tests/python/test_machine_runner.py` (new, tiny two-state machine):
  - a state with no stage raises `LookupError` naming the state (machine_runner 70);
  - a failing `publish` fails the run, records `failed_beat` "publish" and its error in the manifest (89-91).
- `tests/python/test_play_sql.py` (new): decimal returns a number (14), date returns ISO text (16), a list is converted element by element (18), a table loads from rows and empty values are dropped.
- `tests/python/test_sketch_file_source.py`: blank JSONL lines skipped (12); a non-object JSONL line is named by number (18); an undecodable CSV is refused by name (28-29).
- `tests/python/test_launcher.py` (HttpTest): `/api/stop` passes the run id to the launcher and returns its answer (276-278); a stop with no run id is a 400 "stop needs the id of a run".

## Missed lines, before and after (target lines, the module's relevant tests)

| module | before | after |
| --- | --- | --- |
| machine_runner (targets 70, 89-91) | 4 | 0 |
| play/sql (14, 16, 18) | 3 | 0 |
| play/sources/file (12, 18, 28-29) | 4 | 0 (15-16, the invalid-JSON line, is covered by the other suites, not in scope) |
| dashboard/server | 11 (276-278, 332-339) | 8 (332-339) |

## Left for the closeout

`src/dashboard/server.py` `serve_forever` (332-339, task text said 333-339): it binds `0.0.0.0` (hard-wired; the owner rule is loopback only) and blocks on `thread.join()`. A test would have to patch `serve` to a loopback host and patch `Thread.join` to raise `KeyboardInterrupt`: a contrived trick, so not done. The `announce` half is already tested. A seam (a `host` argument to `serve_forever`) would need Morpheus first.
