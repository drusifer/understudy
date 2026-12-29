# Tank State

## Context
- Sprint 16 Phase 0 mechanism is approved by the owner (“proceed”, 2026-10-17) and Tank.
- Toolchain is pinned: CPython 3.12.15, uv 0.13.0, SQLMesh 0.236.3, Python DuckDB 1.5.6, and `@duckdb/node-api` 1.5.6-r.1 (the published Node client build for DuckDB core 1.5.6).
- Added project-local Python manifest/lock/environment, aggregate and language-specific Make targets, a synthetic SQLMesh→Node DuckDB→Python reopen probe, SDLC and README setup instructions. `clean` now preserves `build/build.out` for bobp capture.
- Verified with `bobp make distclean`, fresh `bobp make install`, `bobp make check`, a second `bobp make install`, and `bobp make probe-etl`; all passed. Probe uses temporary synthetic data only. No household CSV was read or copied.
- npm initially rejected unpublished `@duckdb/node-api@1.5.6`; pinned available `1.5.6-r.1` matching DuckDB core 1.5.6 and documented it.
- No commit; SDLC requires a Morpheus-reviewed phase before committing. Worktree also contains sprint planning artifacts from earlier gates.

## Current Task
- **Status:** Complete — Sprint 16 Phase 0 setup/probe and sprint-close SDLC conformance check.
- [x] Record the approved mechanism and exact published package versions.
- [x] Add pinned Node/Python manifests, lockfiles, local environment, and `bobp make` targets.
- [x] Update SDLC and README; verify clean install and repeated install.
- [x] Verify synthetic SQLMesh CSV materialization and sequential Node write/Python reopen against the same DuckDB file.
- [x] Run aggregate tests, lint, and secret scan through `bobp make check`.
- [x] Sprint close: `bobp make distclean`, `bobp make install`, and `bobp make check` passed; a repeated install was idempotent. Updated `docs/SDLC.md` Last verified for Sprint 16 close.

## Next Steps
1. Hand off to Oracle for Sprint 16 document grooming and chat report archive.
2. Preserve private CSV data under ignored `build/runs/`; no household exports were read.

---
## Sprint 22 close 2026-11-01
SDLC verified on a fresh clone; browser group and security-scan recorded in docs/SDLC.md. Open: clean target would delete build/runs (owner to decide).

---
## Sprint 33 close 2026-12-25 (C.1)
sdlc-check PASSED: distclean/install/check from clean exit 0 (689 tests); reinstall left manifest/lock unchanged; no dep change so no security-scan. test-coverage documented in docs/SDLC.md (pytest, pytest-cov already in dev group + uv.lock; via and gitleaks external). Open owner question: keep junit.xml tracked or untrack/ignore. Next: Oracle groom.

---
## S34-1.2 2026-12-27
python-debian 1.1.1: lock consistent (install-py = uv sync --locked, twice, exit 0, lock/manifest hashes unchanged); licence GPL-2.0-or-later (recorded in docs/SDLC.md section 1); no required transitive deps (charset-normalizer is an unlocked optional extra). security-scan FAILS: filelock 4.2.6 has 30 advisories (fix 4.3.0), dev-only via pip-audit[filecache] -> cachecontrol; NOT caused by python-debian (pre-existing). Not fixed, returned to conductor: needs owner decision (upgrade filelock via lock-py, Switch/Tank) or accept with expiry. Next: resolve scan, then S34-1.3.

---
## PACK 2026-12-29 (S34-1.2 closed)
Context: python-debian 1.1.1 verified (lock consistent, install idempotent, GPL-2.0-or-later, no required transitive deps; recorded in docs/SDLC.md). The filelock advisories were fixed by Switch (pinned 4.7.0); security-scan clean.
Current Task: none open. S34-1.2 done.
Next Steps (cold start): 1) read agents/CHAT.md tail and this file. 2) At Sprint 34 closeout run S34-C.1 sdlc-check: bobp make distclean, install, check from clean; second install leaves pyproject.toml/uv.lock unchanged; security-scan (deps changed); update Last verified in docs/SDLC.md. 3) Open owner question from S33: junit.xml tracked or ignored. 4) Hand off via bobp chat.
