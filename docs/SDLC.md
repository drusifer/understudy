# Understudy — SDLC

How this project is built, tested, changed and released — the source of truth for change
management across the whole project. **Owned by Tank**; to change anything here,
ask `@Tank *devops sdlc <what and why>` — the mechanism and this document change together.

## 1. Toolchain

| | Python (the only toolchain) |
|---|---|
| Runtime version | CPython 3.12.15 in `.python-version` |
| Manifest | `pyproject.toml` |
| Lockfile | `uv.lock` (committed) |
| Package manager | uv 0.13.0 |
| Local environment | `.venv/` (gitignored) |
| Test runner | `unittest` (built in); `pytest` 9.2.0 + `pytest-cov` 7.1.0 (dev group) only run the same tests for `test-coverage` |
| Linter | ruff 0.9.10 (dev group); ShellCheck 0.10.0 (system binary, for the shell scripts) |
| Dependency audit | pip-audit 2.10.1 (dev group) |
| Browser check | Playwright for Python 1.64.1 (optional `browser` group; drives the system Chromium, downloads none) |

There is no Node: since Sprint 21 (ADR-0048) the repository has no `package.json`, eslint or `node:test`. The dashboard's browser files (`src/dashboard/page.html`, `page.js`, CSS, fonts) are plain files served as they are: no build, no lint, no test runner; what the page shows is decided in Python (`src/dashboard/server.py`) and tested there. The fonts are copied into `src/dashboard/fonts/` (SIL OFL).

Everything runs in the Python package `src/play` (ADR-0038, ADR-0045, ADR-0047, ADR-0061): `python-statemachine`, DuckDB 1.5.6 (the
SQL an action may run), `dateparser` 1.2.1 and `holidays` 0.107 (dates and business days), `iso18245` (MCC names),
`jinja2` 3.1.6 (plays are templates), `ruamel.yaml` 0.19.1 (plays are read as YAML 1.2, so `70:30` stays text),
`jsonschema` 4.26.0 (the play JSON Schema), `python-debian` 1.1.1 (Sprint 34, Debian-style files; GPL-2.0-or-later, compatible with this GPL-3.0 repo; no required transitive packages, since `charset-normalizer` is only its optional `encodings` extra and is not locked) and `typesafe-sdk` 0.7.5 for Jev, all pinned in `pyproject.toml` and
`uv.lock`; the capture cache lives in git-ignored `.understudy/`. SQLMesh and the MCP source servers were removed in
Sprint 20 when the household ETL became a sketch (a play since Sprint 28). `bin/understudy` is a shell script that starts the Python CLI; the dashboard server is standard-library `http.server` (no dependency). The run database is
opened by one process at a time. Private run output is refused under `data/` and any non-git-ignored
project path (UND-54 AC4).
Other required tools: `make`, `bobp` (agents run every target through `bobp make <target>`),
`gitleaks` on `PATH` for `make secrets` / `make check` and the pre-commit hook, and `shellcheck` (0.10.0, `sudo apt install shellcheck`)
for `make lint` / `make lint-sh`.

## 2. Setup

From a clean checkout:

```sh
bobp make install     # installs the locked uv environment
bobp make test        # Python unit tests; expect "OK"
bobp make hooks       # optional: gitleaks pre-commit hook
```

Nothing is installed globally.

## 3. Make targets

The Makefile is the only entry point; its recipes hold the commands. `bobp make help` lists them.

| Target | Runs | Notes |
|---|---|---|
| `install` | `install-py` | installs the exact lockfile; touches the network |
| `install-py` | `uv sync --locked` | exact Python lockfile install into `.venv`; touches the network on first setup |
| `lock` / `lock-py` | `uv lock --python 3.12.15` | updates `uv.lock` after a manifest change; touches the network |
| `test` | `test-py` | offline; no Jev or browser calls |
| `test-py` | `python -m unittest discover -s tests/python` | `ARGS="test_sketch*.py"` runs only the files matching that pattern |
| `run` | `bin/understudy $(ARGS)` (starts `python -m src.play.cli`) | e.g. `ARGS="run tests/fixtures/coffee/coffee_week.yaml --replay"`; a live run reads `TYPESAFE_API_KEY` from `.env` |
| `dashboard` | `bin/understudy dashboard $(ARGS)` | serves the console over `.understudy/runs` on 0.0.0.0:4180 (all interfaces, no login) |
| `lint` | `.venv/bin/ruff check src tests/python`, then `lint-sh` | ruff 0.9.10 pinned in `pyproject.toml` (dev group); rule sets E, W, F, I, B, SIM, UP, N, C4, PERF, RUF, ERA, ARG, C90 (max complexity 12), PL, T20, RET, PTH, line length 135; test doubles and the CLI stdout are the only per-file ignores |
| `lint-sh` | `shellcheck` over every shell script git knows (tracked or new, not ignored), found by a `sh`/`bash` shebang on line 1, so a new script is covered without editing the Makefile | ShellCheck 0.10.0, default severity (info and up), no `.shellcheckrc`; fails with an install hint if `shellcheck` is missing; `lint` runs it after ruff, so `check` and `push` include it; a `# shellcheck disable=` needs a reason on the line above; scripts today: `bin/understudy`, `scripts/push.sh`, `.githooks/pre-commit`, `examples/farm/collect.sh` |
| `test-coverage` | deletes `.via/index.db*`, then `COVERAGE_CORE=ctrace .venv/bin/python -m pytest --cov=src --cov-context=test --junitxml=build/junit.xml tests/python`, then `via coverage report` | per-test coverage (Sprint 33): pytest runs the same unittest tests; `via` (0.3.0) re-indexes, imports the per-test data and writes `coverage/via-test-quality-report.html`; also writes `.coverage` (git-ignored) and `build/junit.xml` (git-ignored, see section 9); about 60 s; offline; needs `pytest` and `pytest-cov` (both pinned in the dev group, so `install` provides them) and `via` on `PATH`; not part of `check` |
| `secrets` | `gitleaks git` over history + uncommitted tracked changes | needs `gitleaks` installed |
| `hooks` | `git config core.hooksPath .githooks` | installs the gitleaks pre-commit hook |
| `security-scan-python` | `uv export --locked --no-emit-project --no-hashes --all-groups` (dev and browser tools too) then `pip-audit --no-deps --disable-pip` over that file | audits the locked versions against the PyPI advisory database; any advisory fails; touches the network; pip-audit 2.10.1 is in the dev group |
| `security-scan` | `secrets` + `security-scan-python` | clean before a release and after any dependency change; not part of `check` because it needs the network |
| `install-browser` | `uv sync --locked --group browser` | adds the optional browser tools (`playwright`, `greenlet`, `pyee`); a later `install` removes them again; touches the network |
| `test-browser` | `python -m unittest discover -s tests/browser` with `CHROMIUM` (default `/usr/bin/chromium`) | drives the console in a real Chromium: rack, banner, live follow, start and stop, keyboard reach, and text contrast in all six theme and mode looks (UND-80); skipped with a reason when the group or Chromium is missing; not part of `check` |
| `check` | `lint` + `secrets` + `test`, in that order (cheapest first; Sprint 27) | the full gate |
| `push` | `check`, then `scripts/push.sh`: stage all → gitleaks scan of the staged files → commit with `MSG` → `git push --follow-tags origin <current branch>` | the only way changes are committed for publishing and pushed; `MSG="..."` required when anything is uncommitted; `ARGS="--dry-run"` commits nothing and previews; never `--force`; touches the network |
| `clean` | removes `build/`, `coverage/` | keeps the installed environment |
| `distclean` | `clean` + removes `.venv/` | used for the from-clean check |
| `help` | lists targets | parses `## comment` suffixes |

Standard targets deliberately absent:
- `format` — no formatter chosen; ruff's lint rules are the only style tool.
- `build` — nothing is bundled; understudy is used from a checkout.

## 4. Dependencies

- **Add or upgrade Python dependencies:** edit `pyproject.toml`, run `bobp make lock-py`, then `bobp make install-py`.
- **Commit afterwards:** `pyproject.toml` and `uv.lock` together.
- **Who:** Neo adds and bumps dependencies, in the story whose code first imports them. A
  different package manager, a runtime version change or a new language is a mechanism change — Tank's.
- Never hand-edit the lockfile.
- Declare only what the code imports. There is no JavaScript dependency: the page loads nothing from the internet, and
  its fonts (Cinzel, Spectral, VT323, DotGothic16, Antonio; OFL) are committed under `src/dashboard/fonts/`.

## 5. Quality gates

| Gate | Target | Required before |
|---|---|---|
| Tests | `bobp make test` | every handoff to Trin; sprint close |
| Lint | `make lint` (ruff, then `lint-sh`: ShellCheck over the shell scripts) | every handoff to Trin; sprint close |
| Live Jev runs | `bobp make run ARGS="run <play>"` with `TYPESAFE_API_KEY` | UAT only, one run with the owner's go-ahead (Sprint 19). `make test` never calls Jev: tests use a Jev double or `--replay` captures. |
| Secret scan | `make secrets` | every commit (pre-commit hook, if `make hooks` was run); sprint close |
| Security scan | `make security-scan` | a release; any change to `pyproject.toml` or `uv.lock`; sprint close when dependencies changed. An advisory is fixed (upgrade, swap, remove) or accepted by the owner with an expiry (`agents/skills/security/SKILL.md` section 4); never ignored with a flag |
| All of the above | `make check` | sprint close |

## 6. Change management

This document is the project's source of truth for how a change gets from request to done.
Where another document, skill or habit disagrees with it, this one wins — and the disagreement
is reported to Tank so one of them gets fixed.

### Change classes

| Class | Examples | Proposed by | Approved by | Must pass | Recorded in |
|---|---|---|---|---|---|
| Routine | feature, fix, refactor, docs, adding a dependency via section 4 | Cypher story / user request | Morpheus review (Bloop chain) | section 5 gates | `task.md`, commit |
| Mechanism | toolchain, manifest layout, make targets, gates, CI, this document | anyone, via `@Tank *devops sdlc` | Tank + user | from-clean rebuild + section 5 | this file, `agents/CHAT.md` |
| Release | a tagged commit on `main` | user | user | `make check` | git tag on `main`, `CHANGELOG.md` |
| Emergency | hotfix outside a sprint | user | user (may be after the fact) | `make test` at minimum | `agents/CHAT.md`, reviewed at next sprint close |

### Flow

1. **Request** — the user asks; Cypher/Mouse turn it into stories and tasks in `task.md`
   (Tier 1 or Tier 2 planning, see `agents/skills/sprint/SKILL.md`).
2. **Branch** — each sprint works on a `sprint-<N>` branch cut from `main` at Stage 0; it is
   merged into `main` at sprint close, after Cypher's launch. Fixes between sprints go on `main`.
3. **Implement** — through `make` targets only; tests accompany behaviour changes.
4. **Gate** — the section 5 gates pass locally before handoff.
5. **Review** — Trin verifies, Morpheus reviews; Smith gates stories.
6. **Integrate** — agents commit once per phase, after Morpheus's review passes (one commit per
   phase, message `Phase <N>: <summary>`, ending with the agent's attribution line). Outside a
   sprint, agents commit only when the user asks.
7. **Record** — `task.md`, `agents/CHAT.md`, and this file for mechanism changes.

### Rules

- Agents commit per reviewed phase (flow step 6); they never push, merge to `main` or tag
  without the user asking.
- Commit-and-publish is `bobp make push MSG="<message>"` only (never a bare `git commit` +
  `git push`): full gate, stage everything, secret-scan what is staged, commit, push the
  current branch with its annotated tags. Agents end `MSG` with their attribution lines.
  Moving a published tag still needs a manual `git push --force origin <tag>` by the owner -
  the target never forces.
- Never commit: secrets, `.env*`, `node_modules/`, `build/` (bobp output capture), `.via/`, `.mcp.json`,
  `.claude/settings.local.json`. The relative agent-discovery symlinks (`.agents`, `.claude/skills/`,
  `.cursorrules`) are committed.
- **Rollback:** `git revert` the offending commit and publish with `bobp make push`.
- **Changing this document:** only Tank edits it; every edit updates the Last verified line.

## 7. Versioning and release

- **Version lives in:** `version` in `pyproject.toml` (`0.1.0`).
- **Bumped:** only when the owner asks for a release (owner, 2026-10-15). Sprint closes do not
  bump the version on their own.
- **CLI entry point:** `bin/understudy` (a shell script over `python -m src.play.cli`).
- **Artifact:** None — not published; a release is a tag on `main`.

## 8. CI / deploy

None — everything runs locally on the dev Pi. A CI job, if added, must run
`bobp make install && bobp make check`, not raw tool commands.

## 9. Known deviations

- `gitleaks` is a system binary (`~/.local/bin/gitleaks`), not a Python dependency.
  `make secrets` fails with an install hint if it is missing.
- `shellcheck` (0.10.0, installed with apt) is likewise a system binary, not a Python dependency. `make lint-sh` fails with an
  install hint if it is missing.
- `via` (0.3.0, `~/.local/bin/via`) is likewise an external tool on `PATH`, not a project dependency. Only `make test-coverage`
  needs it; `make check` does not.
- `build/junit.xml` is a generated file that every `test-coverage` run rewrites; it lives in the git-ignored `build/`, so the tree
  stays clean (owner decision, 2026-12-29: moved out of the repo root and untracked).
- The dashboard's browser script (`page.js`) has no automated test and no linter (owner: JavaScript is fine in the
  dashboard, Sprint 21). A browser check is done by hand at UAT; page logic that matters lives in Python.
- Network targets: `install`, `lock`, `install-py`, `install-browser`, `lock-py` and `push`.
- The browser check is outside `check` on purpose: it needs a Chromium and the optional group, and takes about a minute. Run it
  after any change to `src/dashboard/` (Tank, owner decision pending on making it a release gate). Playwright's wheel bundles its
  own small Node driver (about 130 MB installed); it is a dev-only detail of that package, not a Node toolchain of this project
  (no `package.json`, no `npm`).

## 10. Conformance check

Run by Tank at sprint close (`*devops sdlc-check`):

1. `bobp make distclean && bobp make install && bobp make check` passes, and `bobp make test` made no network call
   to Jev and launched no browser (unit tests use a Jev double or `--replay` captures); `bobp make test-browser` is run
   separately when `src/dashboard/` changed.
2. `bobp make install` a second time leaves `uv.lock` unchanged (`git status` clean).
3. Every imported package is declared in `pyproject.toml` and `uv.lock`.
4. Every target in section 3 exists in the Makefile.
5. No doc or script tells people to install globally or bypass `make`; no Node file has come back.
6. `.venv/` and `build/` are ignored; runtime pins match the manifest.
7. This sprint's changes followed section 6: right class, right approval, recorded where it says.
8. Nothing under `src/` or `tests/` imports from `seed/`.

---
*Last verified: 2026-12-29 by Tank (Sprint 34 close, S34-C.1: `bobp make distclean`, `install`, `check` from clean: exit 0, 849 tests in about 73 s, ruff, shellcheck and gitleaks clean; a second `install` left `uv.lock` byte-identical and the tree unchanged. Dependencies changed since `main`, so `bobp make security-scan` ran: no known vulnerabilities. `python-debian` 1.1.1 is a direct pin (GPL-2.0-or-later per its upstream licence; the installed metadata carries no licence field, so the licence is recorded here from upstream, compatible with this GPL-3.0 repo), no required dependencies (`charset-normalizer`, `pytest`, `pytest-cov` are optional extras, not locked through it). `filelock` 4.7.0 is pinned in the dev group (advisory fix, Switch). Targets match section 3: `lint` now runs `lint-sh` (new in Sprint 34, documented above), no other new target or gate. `distclean` removed only `build/*` (except `build.out`), `coverage/` and `.venv`; `.understudy/`, `data/`, `.env` and tracked files were untouched.) Earlier: 2026-12-25 by Tank (Sprint 33 close: `bobp make distclean`, `install`, `check` from clean: exit 0, 689 tests in about 25 s; a second `install` left `pyproject.toml`, `uv.lock` and `.python-version` unchanged, and none differs from `main`, so no dependency changed and `security-scan` was not rerun. New Makefile target `test-coverage` documented in section 3: `pytest` and `pytest-cov` are already declared in the dev group and locked, and it ran green on the clean install (689 passed, 99% of `src`, report written). `via` and `gitleaks` are external tools on `PATH`. Open owner question: keep `junit.xml` tracked or untrack and git-ignore it. No new dependency, no Node file, nothing imports `seed/`.) Earlier: 2026-11-06 by Tank (Sprint 32 close: no change to `pyproject.toml`, `uv.lock`, `.python-version` or the Makefile since `main`; `bobp make check` exit 0, 659 tests in about 32 s; `bobp make test-browser` 51 of 51 in about 100 s, three runs in a row. The new code is `src/play/profile.py` (standard library only) and `src/dashboard/box.js`. No new tool or dependency.) Earlier: 2026-11-06 by Tank (Sprint 31 close: no change to `pyproject.toml`, `uv.lock`, `.python-version` or the Makefile since `main`; `bobp make check` exit 0, 637 tests in about 31 s; `bobp make test-browser` 51 of 51 in about 104 s. No new tool or dependency.) Earlier: 2026-11-06 by Tank (Sprint 30 close: no change to `pyproject.toml`, `uv.lock`, `.python-version` or the Makefile since `main` (checked with `git diff main..HEAD --stat` over those four files: empty); the changes are the console page (HTML, CSS, JavaScript) and its browser tests. A full `bobp make check` on the `sprint-30` tree: exit 0, 630 tests in about 31 s; `bobp make test-browser` 49 of 49 in about 109 s, so still not a release gate. No new tool or dependency.) Earlier: 2026-11-05 by Tank (Sprint 29 close: no change to `pyproject.toml`, `uv.lock`, `.python-version` or the Makefile since `main` (checked with `git diff main..HEAD --stat` over those four files: empty), so no dependency review was needed; the new code is `src/play/plan.py` plus console files, plain Python, JavaScript and SVG. A full `bobp make check` on the `sprint-29` tree: exit 0, 636 tests in about 31 s; `bobp make test-browser` 44 of 44 in about 112 s, so still not a release gate. No new tool or dependency.) Earlier: 2026-11-05 by Tank (Sprint 28 close: no change to `pyproject.toml`, `uv.lock` or `.python-version` since `main` (checked with `git diff main..HEAD`), so no dependency review was needed; the package moved from `src/sketch` to `src/play` (`bin/understudy` and this document follow) and the schema to `schema/play.schema.json`; the Makefile changed only in the `dashboard` help text (`--plays`). A full `bobp make check` on the `sprint-28` tree: exit 0, 601 tests in about 30.6 s. `bobp make test-browser` 39 of 39 in about 108 s after one expectation fix, so still not a release gate. No new tool or dependency.) Earlier: 2026-11-03 by Tank (Sprint 27 close: no change to `pyproject.toml`, `uv.lock` or `.python-version` since `main` (checked with `git diff main..HEAD`), so no dependency review was needed; the Makefile changed in one place, the order of `check` (now `lint secrets test`), recorded in section 3 and in `docs/TEST_STRATEGY.md`. A full `bobp make check` on the `sprint-27` tree: exit 0, 586 tests in 29.4 s, the whole gate 36.3 s (was 96 to 101 s). `bobp make test-browser` 39 of 39 in about 100 seconds on two runs with no flake, so still not a release gate (owner: only if it takes seconds). No new tool or dependency.) Earlier: 2026-11-03 (Sprint 26 close: no change to `pyproject.toml`, `uv.lock`, `.python-version` or the Makefile since `main` (checked with `git diff main..HEAD`), so no dependency review was needed; the unit tests (545) and lint passed in the last full `bobp make check` runs of the sprint, and the final line-length fix was checked with `ruff` alone because the owner asked for no further gate run; `bobp make push` runs the full gate before anything leaves the machine. `bobp make test-browser` 39 of 39 in 153 seconds, so still not a release gate. The gate takes 96 to 101 seconds, nearly all unit tests; owner decision 17 asks to move end-to-end checks down the test pyramid (backlog, Sprint 27). The new files are plain Python and plain JavaScript, no new tool.) Earlier: 2026-11-03 (Sprint 25 close: no change to `pyproject.toml`, `uv.lock`, `.python-version` or the Makefile since `sprint-24` (checked with `git diff sprint-24..HEAD`), so no dependency review was needed; `bobp make check` green on the `sprint-25` working tree (491 tests, ruff, gitleaks); `bobp make test-browser` 22 of 22 in about 102 seconds, so still not a release gate; the new stages (`map.allocate`, `map.top`, `map.nest`) use the standard library only. A fresh-clone install was not repeated because nothing it covers changed.) Earlier: 2026-11-02 (Sprint 24 close: no change to `pyproject.toml`, `uv.lock` or the Makefile since Sprint 23, so no dependency review was needed; `bobp make check` green on the `sprint-24` working tree (428 tests, ruff, gitleaks); `bobp make test-browser` 22 of 22 in about 104 seconds, so still not a release gate (owner: only if it takes seconds); the new chart, controls and spending list use the standard library, plain JavaScript and SVG only, with no new tool. A fresh-clone install was not repeated because nothing it covers changed.) Earlier: 2026-11-02 (Sprint 23 close: no change to `pyproject.toml`, `uv.lock` or the Makefile since Sprint 22; `bobp make check` green on the `sprint-23` working tree (362 tests, ruff, gitleaks); `bobp make test-browser` 6 of 6 but 63 seconds, so not a release gate (owner: only if it takes seconds); no new dependency, and the new household and sketch features use only the stages already in the library. A fresh-clone install was not repeated because nothing it covers changed.) Earlier: 2026-11-01 (Sprint 22 close: a fresh clone of `sprint-22` installed from `uv.lock` (`uv sync --locked`), `make check` green there (308 tests, ruff, gitleaks), a second install left `uv.lock` unchanged; `bobp make security-scan` clean over all groups; `bobp make test-browser` 6 of 6; targets match section 3 including `install-browser`, `test-browser`, `security-scan`, `runs`/`dashboard`; no Node file, no unlisted dependency. The check ran on a clone, not `distclean`, because `clean` would delete the owner's real run output in `build/runs`: the `clean` target should leave `build/runs` alone, owner to decide.)*
*Previous verification: 2026-11-01 by Tank (Sprint 21 close: Node removed, Python-only; `bobp make check` green (lint, 233 tests, gitleaks); Makefile targets match section 3; no package.json, eslint, `.mjs` or lockfile other than `uv.lock` remains; the from-clean `distclean` → `install` run was not repeated this sprint because no dependency changed.)*
*Previous verification: 2026-10-30 by Tank (Sprint 19 close: distclean → install → check green; repeated install passed idempotently; Python manifest matches `pyproject.toml`/`uv.lock` including `ruamel.yaml` and `jsonschema`; the old Node player, its tests, the `test-browser`/`test-live`/`install-browser` targets and nine npm dependencies removed with the owner's decisions (one kind of sketch, old commands may break)).*
*Previous verification: 2026-10-17 by Tank (sprint-15 close: clean → check green, browser tests green;
no dependency or mechanism change. Sprint-14 close: clean → check green, browser tests green;
routine dependency `elkjs` per §4. Sprint-13 close: clean → check green; no dependency or
mechanism change. Sprint-12 close: clean → check green, browser tests green; no
dependency or mechanism change. Sprint-11 close: clean → check green, browser tests green; no
dependency or mechanism change. Sprint-10 close: clean → check green; routine dev dependency
`ajv` per §4. Sprint-9 close: clean → check, browser tests 7/7; routine
dependency `@fontsource/antonio` per §4. Sprint-8 close: clean → check, browser tests 6/6; no
mechanism change - the dashboard's request body cap is code, not tooling. Sprint-6 close: Routine
dependencies added per §4 (`@fontsource/*` fonts); eslint browser-globals block now also covers
`src/dashboard/page.mjs` (Mechanism, small, owner-approved with the sprint plan); `.factory/`
git-ignored. Sprint 5: `test-live` outcome checks and the full-house walk-away run).*
