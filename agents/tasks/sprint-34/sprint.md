# Sprint 34: The farm vulnerability play

- **Goal**: The owner runs one play over files describing the Raspberry Pi k3s farm and gets a ranked list of patches (one source package on one node), each scored in relative dollars as risk removed minus patch cost, with a running total and the break-even row marked; CVEs with no fix are listed apart. Four small general platform additions carry it: `map.sql` and `map.debian_rank`, `format:` on written files, declared `columns:` validation, and the `say` action kind.
- **Tier**: Tier 1 (Major).
- **Branch**: `sprint-34`
- **Points**: 31 (story 19, platform 12)
- **Plan**: `docs/sprints/STORY_SPRINT34.md` (UND-125 to UND-131), `docs/sprints/ARCH_SPRINT34.md` (FW-1 to FW-4, ADR-0068 to ADR-0071, formulas in section 6), owner decisions 1-20 in `docs/sprints/OWNER_DECISIONS_FARM_PLAY.md` (closed; nothing re-opens them). Smith approved Gate 1 and Gate 2.

## Rules binding every task

- Levels: L1 bounded gate or check, L2 multi-step in one area, L3 cross-boundary or new design, L4 systemic.
- Tests first, small and minimal (owner rule): a handful of invented rows per formula or rule, tiny fixtures, many little tests, no caches or source changes made for test speed. Whole runs only where only a whole run shows it (the end-to-end run, one multi-file refusal, one nothing-to-patch run).
- No Jev call, no Chromium and no network in any test (ADR-0006): a judge double stands in for Jev; `threats.py` runs on saved responses.
- The repo is public: invented values only (`pi-a`, `pi-b`, `web`, `CVE-2099-0001`). No real hostname, account or address in any tracked file.
- Platform changes stop at the four approved additions. Anything else the play needs is raised to Mouse as a separate decision, not built.
- Formulas live in `farm.yaml` as SQL the owner can read and edit; nothing in `src/play` knows about CVEs, nodes or patches.
- No back-compat shims; American spelling; Edit and Write tools only for file changes; no hand-rolled generic utilities (use python-debian, DuckDB, existing libraries).
- Per phase, the impl chain: Neo (tests first) then Trin UAT, Switch security review, Morpheus review, then one commit `Phase <N>: <summary>` (SDLC section 6 flow step 6). Gate: `bobp make check` green. Phase tasks are 1 to 3 implementation tasks plus the gate tasks.
- Smith's six Gate 2 nits (CHAT, 2026-12-27) are acceptance lines in these tasks: nit 1 (S34-1.3, S34-1.4), nit 2 (S34-5.3, S34-6.3), nit 3 and nit 6 (S34-4.2), nit 4 (S34-5.3, S34-6.3), nit 5 (S34-2.1).
- Merge and push only when the owner asks.
