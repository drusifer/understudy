# Cypher State

## Context
- **What understudy is** (main = 2659171, pushed 2026-10-31): a platform for automating decisions the way their owner makes them. One kind of sketch: a Jinja2-templated YAML file (`--with name=value`) with `sources`, `sinks`, `outcomes`, `data` and a user-written `machine` (python-statemachine). A state's `do:` names a stage type (`map`, `reduce`, `sink`, `sketch`) and `with:` its params; stages are Python functions registered with `@stage` whose signature is the YAML contract; `kind: stage` sources compute a list once; `kind: jev` sources ask Jev (a probability per level); `each` repeats a sketch per row; `each` + `reduce: {action: concat, into: <name>}` folds (each iteration sees what the earlier ones output). A file source ending `.csv` is read with its header as field names. Every non-file read is captured under git-ignored `.understudy/cache/`; `--replay` runs offline.
- **Sprint 20 CLOSED** (merged and pushed; no tag/version bump). The household (`examples/household/household.yaml` + children `judge_payee`, `link_refund`, `place_merchant`, `name_merchant`) replaced the old ETL; the evening is `examples/evening/`. Deleted: `src/etl`, SQLMesh, MCP source servers, `etl run`, old Node examples, `seed/`, old schema. Docs: `docs/SKETCHES.md` (reference), `docs/USER_GUIDE.md`, `docs/DOMAIN.md`, ADR-0047, `CHANGELOG.md`, retro `docs/sprints/RETRO_SPRINT20.md`, owner decisions 1-40 in `docs/sprints/OWNER_DECISIONS_SPRINT20.md`, open items in `docs/BACKLOG.md`.
- **Code:** `src/sketch/` (loader, check, model, vocabulary, conditions, decide, blend, machine, run, registry, stages, stages_rows, stages_pair, dates, mcc, sql, cli, sources/{file,jev,capture,reader}); `src/machine_runner.py`, `src/jev.py`, `src/paths.py`; `src/cli.mjs` is only a launcher (`run`, `check`, both take `--with`). Household tests: `tests/python/test_household.py`, `test_household_naming.py`; fixtures `tests/fixtures/{coffee,household}`.
- **Real-file live run done 2026-10-31** (owner's `data/monarch-2026-ytd.csv`, `data/amex-2026-ytd.csv`, `amex_account=Platinum`): 5,074 records (same as the old ETL), 932 Jev requests, complete; output in git-ignored `build/runs/run-20261031T012507-46140191` (counts only; never print private values). Results: 3,321 placed, **1,706 in category review**, net spending **$433,762** (same suspect figure as Sprint 17).
- **Epic slices left** (`docs/sprints/EPIC_PYTHON_PORT.md`): C = dashboard and watch page over `events.jsonl`; D = delete the last Node (launcher, package.json, eslint, node:test).
- **Owner rules (also in memory):** no back-compat; YAGNI and DRY; ask only about consequential decisions, one at a time, decide the rest and note it; short conversational replies; Jev chooses and never writes; **use the Edit/Write tools for every edit (I broke this about a dozen times in Sprint 20 with sed/python; do not)**; always `bobp make` and `bobp chat`; push only via `bobp make push` and only when asked; commit in its own call after the gate (a `&&` chain once committed after a failed check); American spelling; define names before using them; check the decisions file before asking.
- **Branches:** `main` (pushed), `sprint-16..20` kept; the `understudy-sprint-16` worktree exists, owner said leave it.

## Current Task
Status: Completed. Sprint 20 is closed and pushed. Working tree: only `agents/CHAT.md` modified (bobp writes a chat line on every push/chat; harmless). No sprint is open.

### Progress
- [x] Sprint 20 phases 1-7 delivered (see retro); real-file run done; docs, ADR-0047, retro, backlog written; merged to `main` and pushed.
- [ ] Gates that never ran: per-phase Trin UAT, Morpheus review, Tank confirmation of my `docs/SDLC.md` edits, Oracle groom, Smith test.

## Next Steps
1. Cold start: read `agents/CHAT.md` (last 10 messages), this file, `docs/BACKLOG.md` (section "From the sprint 20 retro") and `docs/sprints/RETRO_SPRINT20.md`. Run nothing heavy; the suite is `bobp make test-py` (11 s) if a check is wanted.
2. Ask the owner (one question) what is next. Candidates, in my order: (a) the 1,706 category-review records: measure per merchant how often the top option is under 0.7 or `none_of_these`, then tune the placement question or thresholds; (b) trace the $433,762 net spending (what is counted that should not be: refunds, credits, transfer legs, external transfers); (c) try `--replay` of the live household run and fix what breaks; (d) epic slices C and D; (e) confirm the three behavior changes with the owner (`amex_account` required; no rubric check when naming; offered categories = Monarch labels containing ": " that are not transfer/payment).
3. Any new owner answer goes into `docs/sprints/OWNER_DECISIONS_SPRINT20.md` (or a new Sprint 21 file) at once, before code relies on it.
4. A new sprint starts from `main` on a `sprint-21` branch with Tank's `sdlc-check` first. Do NOT merge or push without the owner (`bobp make push`).

---
## Update 2026-11-01 (Sprint 21 closed and merged to main 5cd0927; Sprint 22 planned on `sprint-22`, local)
- **Sprint 21** delivered the Python console (read-only, listens on 0.0.0.0, no login) and deleted all Node (ADR-0048). Process misses to avoid: build before stories/gates; docs off the bobp templates (read `agents/templates/` FIRST); edits via sed/python instead of Edit; skill steps skipped (artifacts first, Switch/Tank criteria).
- **Sprint 22** (29 pts, `docs/sprints/USER_STORIES_SPRINT22.md`, template-conformant, Switch and Tank criteria tagged): UND-76 run says how it went, UND-77 see inside a run, UND-78 Jev panel, UND-79 start/replay/stop with a secret, UND-80 CLI and a11y promises. Owner chose watch AND start (`OWNER_DECISIONS_SPRINT22.md`).
- **Sprints 23-24** (`docs/sprints/OLD_VERSION_PARITY.md`): UND-81 richer event stream, 82 statechart diagram, 83 pause/step/stop/`run --watch`, 84 replay a log, 85 decision detail; then 86 YAML editor, 87 typed inputs (owner question OPEN: wanted or plain `--with`?).
- Gates pending: Smith Gate 1 on the rewritten Sprint 22 stories (earlier approval void); Morpheus arch; Switch design gate before UND-79; Mouse plan.
- Sprint 21 docs still off-template: ARCH_SPRINT21, task.md, no UAT plan or security review doc (owner not yet asked to redo).

---
## Update 2026-11-01
PRD written and checked (docs/PRD.md, template _template_PRD.md). Open: typed inputs, review-share target, net-spending figure.

---
## Sprint 22 close 2026-11-01
Sprint 22 launched: 29 pts. Open owner questions: typed inputs; review-share and net-spending targets; TLS by 2027-01-30. Branch sprint-22 local, not merged.

---
## Checkpoint 2026-11-02 (prep-clear)

### Context
- **Sprint 22 is closed** (29 pts: UND-76..80, 88). Everything is on branch `sprint-22`; this checkpoint is followed by merge to `main` and push (owner asked). Last code commit: runs default to `.understudy/runs` (owner decision 3 of Sprint 22), outside `build/`; the 3 existing runs were moved there.
- **The console** (`understudy dashboard`, port 4180, 0.0.0.0): `src/dashboard/{server,view,reads,runs}.py` + `page.html/js`, `controls.js`, CSS. Access secret per start in `.understudy/dashboard.secret` (never printed). Real console was running on 4180 at the time of the checkpoint.
- **Gates:** `bobp make check` 309 tests + ruff + gitleaks; `bobp make security-scan`; `bobp make test-browser` (optional group, system Chromium) 6/6. Docs: `docs/PRD.md`, `ARCH.md`, `TEST_STRATEGY.md`, `UAT_PLAN_SPRINT22.md`, `RETRO_SPRINT22.md`, ADR-0049, security reviews in `agents/switch/`.
- **Owner rules still in force:** Edit/Write only for edits (I broke it with sed/python several times); read the template and the skill before any artifact; one question at a time; American spelling; push only via `bobp make push` and only when asked.
- **Real-data finding:** on the real household run 481 of 932 Jev reads were unsure (<0.7 or none_of_these).

### Current Task
Status: Completed (Sprint 22 closed). Pending: merge `sprint-22` into `main` and push, as asked.

### Next Steps
1. After /clear: run `/init`, read `agents/CHAT.md` (last 10 messages) and this section.
2. If the merge and push did not finish: `git status`, then on `sprint-22` run `MSG="Sprint 22 team chat and state" bobp make push`, then `git checkout main && git merge --no-ff sprint-22` and `bobp make push`.
3. Open owner questions (ask one at a time): typed inputs (dial/faders/stepper/switches) wanted or plain `--with` boxes?; targets for category-review share and net spending; whether the browser check should be a release gate; act on expiries: SEC-002 by 2026-12-01, SEC-005 (secret over plain HTTP) by 2027-01-30 (TLS flags).
4. Next sprint: Sprint 23 "see and drive the machine" from `docs/sprints/OLD_VERSION_PARITY.md` (UND-81 richer event stream first, then diagram, pause/step, replay of a log, decision detail); write stories to `agents/templates/_template_USER_STORIES.md`, Smith Gate 1 with the template's STORIES check, Morpheus arch, Switch design gate, Mouse plan.
5. Not done on purpose: `bobp chat-report` (would reset CHAT.md; owner's call); Sprint 21 UAT plan and ARCH_SPRINT21/task.md off-template (owner not yet asked to redo).

---
## Sprint 23 close 2026-11-02 (prep-clear)

### Context
- **Sprint 23 is closed** (23 pts: UND-89, 90, 91, 92, 81). Five phase commits on branch `sprint-23` (9be3417, 5760c78, 3bc1a2c, 4fca974, 4ce1eaa) plus a closeout commit; NOT merged or pushed (owner decides). `bobp make check` 362 tests green.
- **Owner decisions recorded** in `docs/sprints/OWNER_DECISIONS_SPRINT22.md` 4-8: typed inputs wanted; browser check a gate only if it takes seconds (it takes 63s, so no); SEC-002 and SEC-005 still accepted; review list plus separate pin file; the export's Category decides transfers.
- **Baseline file:** `data/Transactions_2026-11-02T19-14-07.csv` (git-ignored). Ridgewood income $363,348.62, expenses $205,042.27, matched to the cent.
- **Deviation to tell the owner:** UND-81 AC5 was amended during Phase 5 (old logs show `story: false` and stay visible, not "unreadable").

### Current Task
Status: Completed (Sprint 23 closed).

### Next Steps
1. After /clear: `/init`, read `agents/CHAT.md` (last 10 messages) and this section.
2. Owner questions, one at a time: merge `sprint-23` into `main` and push when asked (`bobp make push`); card-side group labels (relabel in Monarch or widen the transfer rule: 169 records, $240,596 count as refunds/credits outside Ridgewood); name unmatched Amex rows for their card; pin spelling (edge spaces).
3. Next sprint: Sprint 24 from `docs/sprints/OLD_VERSION_PARITY.md`: typed inputs, YAML editor, statechart diagram, pause and step, replay of a log, decision detail. Read `agents/templates/_template_USER_STORIES.md` and this skill first.
4. Owner rules in force: Edit/Write only for file edits (broken twice more this sprint: a Python one-liner), one question at a time, American spelling, record owner answers at once, push only on request.

---
## Sprint 24 close 2026-11-02 (prep-clear)

### Context
- **Sprint 24 is closed** (27 pts: UND-93, 94, 95, 87, 82). Seven phase commits plus a closeout on branch `sprint-24`; NOT merged or pushed (owner decides). `bobp make check` 428 tests green; `bobp make test-browser` 22/22 (104 s, so not a release gate by the owner's rule).
- **Delivered:** card payments are transfers by label or link (ADR-0052); `spending.jsonl` and the console's spending list (the owner's question answered: $403,977 over 90 categories, Rent first); `inputs:` typed controls (ADR-0053); the statechart drawn from a Python layout (ADR-0054). Sprint 23 is merged to `main` and pushed (bed2296).
- **Owner decisions** are in `docs/sprints/OWNER_DECISIONS_SPRINT22.md` 4-9. Baseline file `data/Transactions_2026-11-02T19-14-07.csv` (git-ignored).
- **Told to the owner in the stories:** step/pause, replay of a log, decision detail and the editor moved to Sprint 25.

### Current Task
Status: Completed (Sprint 24 closed).

### Next Steps
1. After /clear: `/init`, read `agents/CHAT.md` (last 10 messages) and this section.
2. When the owner asks: merge `sprint-24` into `main` with `git merge --no-ff` and push with `bobp make push` (no tag unless asked).
3. Owner questions, one at a time: relabel the few purchases under card-side labels in Monarch (Depop, Soho Deli, Levy Restaurants); the negative `Refund` category and oddly grouped categories in the spending list.
4. Next sprint: Sprint 25 from `docs/sprints/OLD_VERSION_PARITY.md` (step, pause, resume, `run --watch`; replay of a log; decision detail; YAML editor). Read `agents/templates/_template_USER_STORIES.md` and this skill first; work any target figure out on the real data before the gate.
5. Owner rules in force: Edit/Write only for file edits, one question at a time, American spelling, record owner answers at once, push only on request.

---
## Sprint 33 stories 2026-12-25

### Context
- Sprint 33 (Tier 2, test quality, branch sprint-33): `docs/sprints/STORY_ARCH_SPRINT33.md` story half done; UND-121 (coverage gaps, 6), UND-122 (two slow tests, 2), UND-123 (shared household runs, 3), UND-124 (batch path-missing, 1). Baseline 659 tests, 98%, 79 missed; named-file targets 0 missed.
- Architecture done by Morpheus. Smith rejected once (TEST=F, SCOPE=F). Revised: UND-123 and UND-124 are audit-first (audit table in closeout; what changes follows from the audit; UND-124 targets the report's flagged tests, not "five"); time is a recorded before/after measurement, not a pass condition; "little or nothing to change, with the audit table" is an accepted outcome (matches UND-122).

### Current Task
Status: Revised stories handed back to Smith for re-review (Gate 1).

### Next Steps
1. Smith re-reviews; then Mouse plans UND-121..124 (audit tables are closeout deliverables).

---
## Sprint 33 launch 2026-12-25

### Context
- Launched (C.6). CHANGELOG entry and BACKLOG section verified against the closeout (no edits needed). Status lines set to Complete in STORY_ARCH_SPRINT33.md and agents/tasks/sprint-33/sprint.md. Branch sprint-33 not merged, not pushed.
- Owner decisions open: UND-124 yes/no; untrack junit.xml; silent unreadable-date fix; merge to main and push (`bobp make push MSG="..."`).

### Current Task
Status: Completed (Sprint 33 launched).

### Next Steps
1. Ask the owner the open decisions one at a time. 2. Sprint 34 proposals are in RETRO_SPRINT33.md.

---
## Update 2026-12-27 (Sprint 34 story, Tier 1)
- Wrote `docs/sprints/STORY_SPRINT34.md`: UND-125..131 (patch unit, threat join, chain+controls, scoring, ranked report, unpatchable, play+fixtures+docs). First: 125 and 126. Assumptions listed (0-1 maturity, plain relative dollars, threat fetch script last slice, advisories.py drops urgency). No open owner questions.
- Next: Smith Gate 1 review; then Morpheus arch (Tier 1 loop), Smith, Mouse plan, Morpheus review, Neo.

## Update 2026-12-27 (Sprint 34 story revised after Smith Gate 1 reject, 9 findings)
- Revised STORY_SPRINT34.md: report.csv+report.txt (16 fields, chain as ' > ' string); one notes.txt + run summary (incl. break-even count, total risk removed, oldest as-of); Jev no answer = run STOPS listing all CVEs; all input errors collected; input-files table, maturity anchors, starter mitigations/chain_rules; per-patch cost limit; threats.py usage/exit codes/as_of; Jev-placed chains in notes; unpatchable sort. Next: Smith re-review, then Morpheus arch.

## Update 2026-12-27 (story aligned to ARCH_SPRINT34 s12 deltas, decisions 16-20)
- STORY_SPRINT34.md: status/size 31 pts (story 19, platform 12), six phases; declared columns table + output formats; Jev key/capture needed (no stop-listing); UND-126 split into 126 (1 pt) and 126b script (2 pts); AC edits for 125/127/128/129/131; Out of Scope = four approved platform additions; Smith's 3 nits done. Next: Smith Gate 2.
- 2026-12-27: UND-126 AC5 reworded (vector shape checked by map.sql beat; declared columns check epss only); threats table cvss_vector is plain text. No other 'pattern' mention in the story.

---
## PACK 2026-12-29 (Cypher, Sprint 34)
### Context
- Sprint 34 = the farm vulnerability play (owner decisions 1-20 in `docs/sprints/OWNER_DECISIONS_FARM_PLAY.md`, closed). Story: `docs/sprints/STORY_SPRINT34.md` (UND-125..131 incl. 126b; 31 pts = story 19 + platform 12; six phases per `ARCH_SPRINT34.md` s10). Gate 1 rejected once (9 findings, fixed); revised again for ARCH s12 deltas; Smith Gate 2 pending.
- Key story rules: report.csv/report.txt (16 fields, explicit `format:`), notes.txt for every default, Jev key or capture needed to run, `choices.csv` overrides, declared `columns:` validation refused before start (exit 2), `say` summary, costs per patch (known limit).
- UND-126 AC5 split (done in the story, Morpheus's ask): a bad `epss` (not a number 0 to 1) is refused before start with the other input errors via declared columns; a malformed CVSS vector (v3.0/3.1/4.0, four metrics) is checked by a `map.sql` beat and fails the run (exit 1) naming the CVE and the vector. `pattern` column key was removed in Phase 1 (regex hang), so no `pattern` anywhere in the story. Verify the story says "exit 1" for the vector case: current AC5 says "fails the run" without the exit code; add "(exit 1)" if Smith/Morpheus want it explicit.
### Current Task
Story work complete; waiting on Smith Gate 2. No code written by me.
### Next Steps
1. Read `agents/CHAT.md` (last 10) and this file; open `docs/sprints/STORY_SPRINT34.md`.
2. If Smith rejects Gate 2, fix his findings in the story only (Edit tool), re-handoff to `@Smith *user review`.
3. Optionally add "(exit 1)" to UND-126 AC5 for the vector failure.
4. After approval: Mouse plans (tasks S34-*), Neo implements; at close run `*pm launch`.
