# Agent State

Keep this working-memory file current. Preserve exactly these three top-level sections; see the
State Management Protocol in `agents/skills/bob-protocol/SKILL.md` for entry and exit steps.

## Context
- **Recent decisions:** Sprint 34: filelock pinned 4.7.0 in dev group (lock-only change; scan clean). S34-1.6 Phase 1 gate clear (no blocking findings).
- **Key findings:** SEC-011 (Med, sql.load name/column injection before lockdown), SEC-012, SEC-013, SEC-014 (Low) all fixed and re-verified. map.sql lockdown (enable_external_access=false + lock_configuration + threads=1) holds against ATTACH/COPY/read_*/INSTALL/LOAD/SET/PRAGMA.
- **Important notes:** Details in the dated sections below. Probe scripts live in the session scratchpad only. Risk acceptance is owner-only; src fixes go to Neo.

## Current Task
- **Status:** Complete
- **Assigned to:** Switch
- **Started:** 2026-12-27
- **Description:** Sprint 34 Phase 1 security gate (S34-1.6) and filelock advisory fix (S34-1.2).
- **Progress:** Done; handed to Morpheus for *lead review S34-1.7.
- **Blockers:** None
- **Consultations:** Neo fixed SEC-011..013; coordinator fixed SEC-014.

## Next Steps
- **Immediate next action:** Phase 3 (S34-3.4) done: CLEAR 2026-12-29, handed to Morpheus S34-3.5. Re-review the committed replay capture for real data if it lands.
- **Phase 5 (S34-5.5) 2026-12-29:** CLEAR, no blocking findings. security-scan clean. tables.py/sink validation/say/sql column quoting (NAME regex + double quotes)/publish checked. Low: sink `path` unconfined (absolute or `..` escapes run dir; pre-existing, play files trusted). Handed to Morpheus *lead review 5.
- **Waiting on:** Morpheus Phase 5 review.
- **Planned work:** On Phase 2: run bobp handoff switch <task>, review diff, bobp make security-scan/secrets/lint, post verdict line and handoff to Morpheus.

---
*Last updated: 2026-12-29*

---
## Update 2026-11-01
Baseline review agents/switch/reviews/2026-11-01-console-and-run-pipeline.md: SEC-001 Medium open, SEC-002 accepted by owner until 2026-12-01, SEC-003 Low, SEC-004 Info; dependency audit not run. Next: threat-model UND-79 secret at Sprint 22 design gate.

---
## Sprint 22 close 2026-11-01
SEC-001..009 handled; open: SEC-002 (expires 2026-12-01) and SEC-005 (2027-01-30), both accepted by the owner. Next: re-review when Sprint 23 changes the event stream (SEC-004 closed).

---
## Sprint 33 design gate 2026-12-25
No blocking findings (tests-only; temp dirs, no live keys/network; Makefile rm -f fixed .via/index.db*). Next: Mouse plans sprint 33; re-review only if production code/deps change.

---
## Sprint 33 Phase 1 security gate (1.4) 2026-12-25
No blocking findings. LANGUAGES=["en"] only narrows dateparser locales: less work on hostile text (DoS reduced), no new input surface. Non-English text now None; fails closed: ordered conditions return False on None, operand validation rejects non-dates, stages_pair to_date(None) raises TypeError loudly (pre-existing for any unparseable date; Info, availability only). No pyproject/uv.lock change, security-scan skipped; gitleaks clean. Next: Morpheus *lead review 1.5.

---
## Sprint 33 Phase 3 security gate (3.4) 2026-12-25
No blocking findings. Only test_sketch_check.py (8 tests) plus docs/agents changed; src, pyproject, uv.lock untouched; tests use tempfile Workspace over repo fixtures, no network, secrets or deps. Next: Morpheus *lead review 3.5.

---
## Sprint 33 Phase 4 security gate (4.4) 2026-12-25
No blocking findings. unused_variables seen-guard compares Path.resolve(), probed A->B->A, self-call, symlinked alias (x->x_link->x), mutual d<->e: all terminate, no RecursionError. Schema also forbids "/" in play: names (^[^/]+\.yaml$). on_empty enum still enforced by schema/play.schema.json:200 (fail|fallback|skip), identical to removed ON_EMPTY, so nothing newly accepted. No deps change; bobp make secrets clean. Next: Morpheus *lead review 4.5.

---
## Sprint 33 Phase 5 security gate (5.4) 2026-12-25
No blocking findings. Finding (Low, fixed): serve() default host 0.0.0.0, all 10 test call sites (test_launcher, test_dashboard, _hold, _replay, _reads) bound all interfaces; now host="127.0.0.1". src untouched; 140 tests, lint, secrets pass. Next: Morpheus *lead review 5.5. Consider (Neo/Morpheus) making serve() default loopback.

---
## Sprint 33 Phase 2 security gate (2.4, late) 2026-12-25
No blocking findings. Process miss: phase committed as 7c1274e before this review. Tests plus JSON fixture only; src untouched (0 files). Fixture is six synthetic merchants, no account numbers; new test code uses a temp dir, no network, no live Jev, no .understudy reads; secrets clean. Next: Morpheus *lead review 2.5.

---
## Sprint 34 S34-1.2 deps fix 2026-12-27
filelock 4.2.6 -> 4.7.0 (30 advisories, dev group via pip-audit). Added "filelock==4.7.0" to pyproject dev group (make lock-py cannot upgrade a pinned transitive; manifest pin is the documented path). uv.lock changed only filelock. security-scan: No known vulnerabilities found; lint green. Nothing committed. Next: Tank closes S34-1.2.

---
## Sprint 34 S34-1.6 Phase 1 security gate 2026-12-27
Verdict: No blocking findings. Lockdown (enable_external_access=false + lock_configuration + threads=1) held against ATTACH, COPY, read_csv/json/text, glob, http, INSTALL/LOAD httpfs, SET/RESET/PRAGMA, EXPORT/IMPORT, CREATE SECRET; multi-statement runs but is harmless. Findings (to Neo): SEC-011 Med: sql.load interpolates piece name and columns keys unescaped before lockdown (repro: name `x*') UNION ALL SELECT content FROM read_text('secret.txt') --` read a file; pre-existing, quoting incomplete; map.sql docstring "cannot read any file" overstated until fixed). SEC-012 Low: deeply nested JSONL line -> RecursionError. SEC-013 Low: validate.nearest quadratic (25s, 2000x20000). SEC-014 Low: collect.sh ssh host from file can start with "-" (use `ssh ... -- "$host"`), awk -v host mangles quotes/backslash/&; a compromised Pi can spoof host lines (Info). Info: SQL errors show run-dir path; no memory/size caps (advisories.py, files). validate.py runs no play-supplied regex (only constant patterns). advisories.py: fixed https URL, json.dumps output, safe. Deps scan/secrets clean. Next: Morpheus S34-1.7; re-review SEC-011 fix when Neo lands it.

---
## Sprint 34 S34-2.4 Phase 2 security gate 2026-12-29
CLEAR. Diff: farm.yaml, sample threats/workloads, 3 test files; no src, no --with change. Threat file validated by declared columns and linear-time CVSS regex; values never interpolated into SQL. Fixtures invented. security-scan clean. Low/info: `today`, range/count props are Jinja-substituted into SQL text (owner-local --with, no trust boundary); optional later hardening: typed prop kind for date. Next: Morpheus S34-2.5.

---
## S34-1.6 re-review 2026-12-27
SEC-011 (names/columns limited to ^[A-Za-z_][A-Za-z0-9_]*$, counter-named stage file, path quote-escaped), SEC-012 ("is nested too deeply" sentence), SEC-013 (0.1s), SEC-014 (collect.sh host regex + `--`) all verified against original repros; lockdown probes unchanged. lint/secrets green. Verdict: No blocking findings; handed to Morpheus S34-1.7.

---
## S34-4.4 Phase 4 security gate 2026-12-29
CLEAR. Diff: farm.yaml (impact/fixes/patch_risk/patch_cost/scored), reboot_packages.csv, sample costs.csv. CSVs load as typed columns (min 0, unique node) into the locked-down DuckDB; none interpolated into SQL. New props (default_loss, hours_per_patch, reboot_cost) are bounded count/range. Division safe: 1+replicas>=1; zero-impact branch handled; negatives blocked by min 0; risk_removed <= impact via 1-product(1-L). Samples fictional (pi-a/pi-b). security-scan clean. Low: node/workload names flow unescaped into output CSV (formula injection if opened in a spreadsheet); same owner-local trust as before. Next: Morpheus S34-4.5.
