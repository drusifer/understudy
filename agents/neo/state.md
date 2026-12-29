# Neo State

## Context
- Sprint 34 (branch `sprint-34`), the farm vulnerability play. Plan: `docs/sprints/STORY_SPRINT34.md`, `ARCH_SPRINT34.md` (formulas in section 6), owner decisions in `docs/sprints/OWNER_DECISIONS_FARM_PLAY.md`. Phases 1-5 are committed (last: 12e8a5a). Phase 6 work is uncommitted; board not ticked (Mouse ticks).
- Owner rules: `bobp make` only (`bobp make test ARGS="test_farm*.py"`; there is no test-q); Edit/Write only for file changes (never heredocs, printf, sed, awk, inline Python); tests first, small, tiny invented fixtures; no Jev, Chromium or network in tests; public repo, invented values only (`pi-a`, `CVE-2099-*`); no back-compat shims; American spelling; no commit or push unless asked; the Edit tool drops trailing spaces in replacements.
- Known not-ours: ResourceWarnings from test_launcher / `Launcher.start` pipes.
- Farm layout: `examples/farm/farm.yaml` (writes report.csv, report.txt, notes.txt, unpatchable.jsonl), `choose_chain.yaml`, starters `mitigations.csv`, `chain_rules.csv`, `reboot_packages.csv`, scripts `collect.sh`, `advisories.py`, `threats.py`; invented sample in `examples/farm/sample/`; farm test harness `FarmCase` in tests/python/test_farm_patches.py (`play` reads pieces via Fragment, `report` is a whole run).
- Known note for the guide: a CSV cell starting with =,+,-,@ is not escaped (Switch S34-5.5). The "no choices" message is the engine's generic optional-file announce (owner to decide).

## Current Task
- S34-6.1 (threats.py, 9 tests) and S34-6.2 (fixtures, replay, tests) DONE, uncommitted.
- S34-6.2: `sample/threats.jsonl` CVE-2099-0001 vector now local/PR:L/UI:R (ambiguous, so Jev is asked once); one live Jev read recorded `examples/farm/sample/replay/asked.choose_chain[0].reading.{jsonl,meta.json}` (Jev chose the 3-tactic chain at 0.6); `tests/fixtures/farm/{report.csv,notes.txt}` hand-computed; `tests/python/test_farm_sample.py` (3 whole runs: end to end, refused from four files, nothing to patch; plus stale boundary, freq 0 and 1, choice with no threat row). Replay command exits 0, writes the four files, report matches the hand-computed one. `bobp make lint` and `bobp make check` green (852 tests).

- S34-6.7 (test speed sweep) DONE, uncommitted: farm tests 80.1 s -> 43.4 s, full suite 107.6 s -> 69.9 s (849 tests). `FarmCase.play(..., stubs=, pieces=)` reads only named pieces/beats (a name not in PIECES is a beat); chain/jev tests stub `threat_facts`; scoring/threat tests merge cases over several nodes; ReportCase.setUpClass shares the default run. Three tests merged (worked example, two reboot tests, no-fix-yet) with every assertion kept.

- S34-C.3 D1 and S34-C.2 D-A DONE, uncommitted: `src/play/cli.py` `_values` refuses a malformed `--with today=` (DATE_NAMES) before any beat, exit 2, one line; blank still means today. Farm threats test pins the exact line (old test only checked exit and value substring, so DuckDB text passed). Long-list timing test 3000 -> 1000. lint, check, test-coverage green (850, 99%).

## Next Steps
1. Gate tasks: Trin `*qa uat S34-6.3`, Switch, Morpheus, then the conductor commits `Phase 6: ...`.
2. Remaining Phase 6 work for others: guide in the owner's words, `docs/DOMAIN.md` glossary, `docs/CHANGELOG.md` (UND-131 AC5-7, S34-6.4 or as Mouse plans).
3. After a play or rubric edit that changes the ambiguous CVE list or the choose_chain question, the committed replay goes stale: it needs a new live read and the owner's go-ahead (key in `~/.config/understudy/typesafe.env`; never print it).
