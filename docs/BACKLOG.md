# Backlog

Groomed by Cypher from the sprint 1-3 retros (2026-10-15). Owner, 2026-10-15: recard is no longer
a goal - no migration work. README done in the post-sprint docs groom. Not yet sized or ordered beyond
"Next" vs "Later".

## Sprint 16 (owner, 2026-10-17) - staged local ETL with Jev-guided categories - DONE (launched 2026-10-27)
- UND-46..48: Monarch and Amex CSVs reconciled with SQLMesh and DuckDB, merchants categorised by Jev
  from a fixed taxonomy, a review file and a summary. ADR-0037.

## Next (from the sprint 16 retro and the owner, 2026-10-27)
- Sprint 17 stories drafted in `docs/sprints/USER_STORIES_SPRINT17.md` (UND-49..54): the source servers
  that serve each export as JSONL, the sign-flipped match, transfers kept as two linked records,
  refunds linked to their merchant, categories with a Noul check and MCC names for new ones, and a
  JSONL result. Needs Smith Gate 1 and an architecture.
- Python for all of understudy (owner, 2026-10-27): its own epic. Statecharts on `python-statemachine`'s
  YAML, ETL stays SQL on DuckDB, Jev through `typesafe-sdk`. Risks: `elkjs` flow layout and `xstate` have no
  Python equivalent; check the SDK's per-answer probabilities and the YAML coverage of `turn:` first.
  See `agents/cypher/platform_decision_2026-10-27.md`.
- The owner's workbook comparison (4,666 of 4,672 IDs matched) needs a baseline or crosswalk before a
  category score means anything: its `Category` and `Category_Ontology` disagree on 2,522 rows. (Neo)
- A `judge-trace` make target is missing from this worktree's Makefile although the Trin skill expects it. (Trin)
- A real-shaped test fixture with sign-flipped pairs and transfers, so a matching rule is tested before real data. (Trin)
- Record ADRs for Python-for-all and no-XML; add an ETL section to `docs/USER_GUIDE.md`. (Oracle)
- Commit at each phase gate as the SDLC says, and run `git status` before a sprint starts. (Mouse)
- ETL results as JSONL (owner's JSONL-in/out principle), the run visible in the dashboard, and a way to pin Jev's
  category choices between runs. (Smith)

## Sprint 2
Done - see `CHANGELOG.md` (HTTP target; hookless pages with the generic page app).

## Sprint 3
Done - see `CHANGELOG.md` (one `sketch.yaml` per sketch; MCP target, local and remote; Jev-chosen
tool arguments). Decisions: ADR-0011..0013. Owner confirmed (2026-10-15): Jev chooses argument
values, never writes them - understudy is constrained automation by design.

## Sprint 4
Done - see `CHANGELOG.md` (live watch page, pause/step, replay, the log as an event stream).
Decisions: ADR-0014..0016.

## Sprint 5 (owner, 2026-10-16) - a decision engine: gates, scores, Jev - DONE (launched 2026-10-16)
Owner: "I prefer horror films, and I want to go in the evenings but only if row E, F, or D is
available (in that order), seats together but not too far from the center." Shaped in chat on
2026-10-16; the general case is a **filter over JSON rows** - constraints and scores pick the
subset worth a closer look, and Jev makes the qualitative calls. Owner decisions:

- **Several MCP servers per sketch** (mcpServers entries, inline or `servers.json`). Facts about
  one film are joined across servers by its title.
- **Fake ratings server** in the repo: a made-up tomato score and made-up audience reviews per
  film; no key, no network. (Rotten Tomatoes has no open API; OMDb has the score - not used.)
- **Gates** are hard pass/fail tests on an answer row's fields, code-free YAML: `is`, `in`,
  `at_least`, `at_most` (numbers, and `HH:MM` times), and `any` (one of several groups passes).
  Example: horror scoring 70+, **or** any film above 90 - the "automatic yes" decides the film
  only; evening and seat rules still apply.
- **Scores** rank what passes the gates. Each factor maps one field to 0..1 - `range: [from, to]`
  (linear, either direction, clamped) or `order: [E, F, D]` - and its **weight shapes the
  curve**: score = position ^ weight (rows E/F/D at weight 1: 1, 0.67, 0.33; at weight 2: 1,
  0.44, 0.11). The option wanted most has the biggest bearing.
- **Factors multiply** into the total (a weighted geometric mean), so a higher weight counts for
  more, and a zero anywhere (the bottom of a range) drops the value.
- **Walk away**: if nothing passes the gates or every total is zero, the understudy leaves - an
  end state, exit 0, the log says what ruled out what.
- **Centreness scales with the theatre**: the box office answers each seat's `centre` from 0 (end
  of row) to 1 (middle), scaled by that screen's row width; closer is better (a scored factor).
- **Jev's qualitative part is a Score question in the YAML**: what it looks at (e.g. the film's
  reviews), the instructions and the levels ("bored" ... "loved it"); its 0..1 answer is a
  weighted factor like any other.
- **Shortlist, then Jev picks**: the top totals form a shortlist; Jev makes the final Choice among
  them, coloured by a **mood** (fun, serious, dramatic, romantic).
- **Preferences are inputs**: the sketch declares them - the mood (a choice) and each weight
  within a range, with defaults - and the run sets them from the command line in sprint 5.
- Out for now: Jev choosing weights (it would be writing numbers; maybe later as levels it
  chooses); scoring a showing by its best seats (picks are made one move at a time).
- Superseded: "all preferences are hard rules" and `order` keeping only the best available - an
  order is now a scored curve; only gates are hard.
- **Shortlist = everything that qualifies** (owner): every value with a total above zero, unless
  the sketch bounds it with the same words, e.g. `shortlist: { at_most: 5 }` (the top 5 totals)
  or `{ total: { at_least: 0.3 } }`.
- **Example defaults** (proposed by Cypher, owner OK'd proposing; tweak later): every weight an
  input in `[0, 3]`; row `order: [E, F, D]` weight 2; `centre` `range: [0.3, 1]` weight 3;
  `tomato` `range: [70, 100]` weight 1; Jev's audience Score weight 2; mood default `fun`;
  shortlist unbounded.
- Sprint 5 branches from main (51fa684); the first story draft (`USER_STORIES_SPRINT5.md`,
  hard rules only) is to be rewritten from this.

## Sprint 6 (owner, 2026-10-16) - the dashboard, with atmosphere - DONE (launched 2026-10-16)
Design approved on a clickable mockup - **`docs/design/DASHBOARD.md`** is the brief. Owner decisions:
- `understudy dashboard <folder>`: a folder of sketches to choose from; each sketch's inputs define
  its controls. Knobs are set **before** a run; Play starts it (not live tuning).
- A new **switch** input (on/off) turns a gate on or off with `when: <switch>`.
- Access panels edit factor parameters and the moods; edits are **saved to the sketch**; turning
  POWER off and on resets the sketch to its **factory defaults**.
- "11" is how a perfect 1.0 is shown. Square lit Play button; green glowing READY lamp.

## Sprint 9 (owner, 2026-10-16) - themes - DONE (launched 2026-10-16)
- UND-36: THEME switch - steampunk, professional, starship.

## Sprint 15 (owner, 2026-10-17) - flair and real gauges - DONE (launched 2026-10-17)
- UND-42: five gauges from the run's lines (start line now carries `limits`); steampunk leather,
  screws, ornate edge, valve bulbs, needle meters; starship power-bar readouts; professional cards.
- Next: steampunk's flow labels are small inside the round tube. (Smith)

## Sprint 14 (owner, 2026-10-17) - the statechart as a flow - DONE (launched 2026-10-17)
- UND-41: layered flow (elkjs); rectangular screens; decision power bar.

## Sprint 13 (owner, 2026-10-17) - questions that know the inputs - DONE (launched 2026-10-17)
- UND-40: every Jev request sees `inputs`; `pick.with` removed; the evening's questions use them.
- Next: the evening's horror taste is fixed in a gate; a `genre` choice input would let it follow too. (Cypher)

## Sprint 12 (owner, 2026-10-17) - one move at a time - DONE (launched 2026-10-17)
- UND-39: STEP and PAUSE/RESUME on the dashboard; the printer opens on a release latch.

## Sprint 11 (owner, 2026-10-16) - light and dark - DONE (launched 2026-10-16)
- UND-38: MODE switch (AUTO / LIGHT / DARK); six looks; LEDs follow their faders; phone layout of the bay.

## Next (from the sprint 11 retro)
- Steampunk light is an override list over `page.css`; moving steampunk's colours into variables would make it a variable block like the others. (Morpheus)
- A contrast check in the browser test (still by eye). (Trin)

## Sprint 10 (owner, 2026-10-16) - a schema for sketch.yaml - DONE (launched 2026-10-16)
- UND-37: `schema/sketch.schema.json`, editor line in every example, kept in step with check by tests.

## Next (from the sprint 10 retro)
- The bay's edit box could offer the schema's completions (it is a plain textarea today). (Smith)
- Try the schema in a real editor (VS Code YAML extension) and note any rough edges. (Trin)

## Next (from the sprint 9 retro)
- DONE in sprint 10: a JSON Schema for `sketch.yaml` (UND-37).
- Measure contrast in the browser test instead of by eye (professional AC3). (Trin)
- The tube's labels still overlap round "looking" in every theme - the sprint 6 item below. (Smith)
- Styling each new control three times is the cost of themes; keep new controls built from the shared custom properties. (Morpheus)

## Sprint 8 (owner, 2026-10-16) - behind the printer - DONE (launched 2026-10-16)
- UND-35: REMOVE the printer to edit the sketch's YAML with a cheat-sheet sticker; saved as typed; the tube redraws.

## Next (from the sprint 8 retro)
- `src/dashboard/page.mjs` is now ~640 lines: the split below is overdue. (Neo, Morpheus)
- Browser-test the bay's read-only-while-running and its reload on POWER and drawer saves (UND-35 AC4-5). (Trin)
- The sticker takes ~40% of the bay; let it fold away to give the YAML box room. (Smith)

## Next (from the sprint 6 retro)
- Tube labels still crowd when a state has several guarded exits (evening's "looking"); try label
  leader lines or a label-collision pass. (Smith)
- DONE in sprint 7: the "seats together" toggle became a number-of-tickets stepper (owner).
- `not offering ... yet - already answered` should not say "yet". (Smith)
- `src/dashboard/page.mjs` is ~550 lines: split the tube drawing and the panels into modules. (Neo)

## Next (from the sprint 5 retro)
- DONE on sprint-5: **Wait for every fact, unless it scores a perfect 1** (owner decided, 2026-10-16; "11" is how the dashboard shows 1.0): a decided argument
  offers nothing while any value is held back - except when a value scores 100% on a factor
  turned to 11, which wins outright at once (see Sprint 6 "Knobs that go to 11"). (Morpheus)
- Extract the decision path (`decided`, scores, standing) from `src/apps/mcp.mjs` into its own module. (Neo)
- Watch page: group a step's removed values by reason ("together 1 < 2: 64 seats"). (Smith)
- `test-live`: a step budget per example, so a run that wanders fails. (Trin)
- A short "Deciding" cheat-sheet in USER_GUIDE. (Oracle)
- Debt: spent values never come back if the app changes (ADR-0017).

## Next (from the sprint 3 and 4 retros)
- Scope `showing` to results for generic MCP sketches (today it also searches tool descriptions). (Morpheus)
- "not offering ... yet" should not say "yet" for array/object arguments a result can never fill. (Smith)
- Watch page: shorten a stall message's raw view JSON; show what Jev read for a step on demand. (Smith)
- A Playwright UAT script for the watch page kept in the repo (and a make target - Tank's call). (Trin)

## Next (owner, 2026-10-27) - the evening example on real movies
- `examples/evening` picks from real films: TMDB now-playing (film list, genres, review text) joined with Rotten Tomatoes % (OMDb `Ratings`, or a hand-filled `title,year,tomato` CSV while the OMDb key is not yet active). Showtimes and seats stay simulated; tests keep an offline fixture; the OMDb call replaces the CSV outright, no fallback chain.
- Owner put keys in `.env` (gitignored): `TMDB_API_KEY` works; `OMDB_API_KEY` was still rejected ("Invalid API key!") 2026-10-27 after the activation link. `make run` and `make test-live` source `.env`; `make test` does not.
- Natural first public customer of the Sprint 16 ETL: films are the raw table, tomato scores the join, the per-film OMDb fetch a data-demand stage. Wait for it, or ship on the CSV first (owner chose to backlog and do sprint 16 first).
- Test constraints: `tests/evening.test.js:92-104` (Night Shift tomato 82, 3-5 reviews, horror both >=70 and <70, non-horror both >90 and <=90); Jev doubles in `tests/jevScore.test.js`, `tests/dashboardRun.test.js`, `tests/browser/dashboard.test.js` match /scream|best scare/ in reviews. Gates may need retuning to real scores.

## Later
- Watch page: reconnect a live page that lost its stream mid-run (today: "connection lost", reload). (Morpheus)
- Split `src/watch/page.mjs` into model and DOM when it next grows. (Neo)
- OAuth for remote MCP servers (sprint 3 does token headers only). (Morpheus)
- MCP resources, prompts and notifications in the view; cache the tool list until `list_changed`. (Morpheus, Neo)
- A test that drops a remote MCP server mid-run (`connection-lost` is unit-tested only). (Trin)
- `check` could warn about `calls:`/`values:` naming a tool the server does not have (needs the server running). (Smith)
- Typing into text fields on pages (needs a source for the text). (Morpheus)
- Auth headers / cookies for the HTTP target. (Morpheus)
- Make the first-move and stall limits configurable (`--wait`). (Neo)
- `npm test` with `--test-timeout`, so a hanging test fails instead of freezing the suite. (Trin)
- `check` could warn when a generic-page part has no `showing` guard. (Smith)
- Scenario file / multi-actor runs (only if useful for understudy itself).
- A second Ctrl-C should say "stopped at once" instead of whatever error closing causes. (Neo)
- `unexpected error:` should say how to get the stack (e.g. `UNDERSTUDY_DEBUG=1`). (Neo)
- `make test-live` should check each run's final `outcome`, not only the exit code. (Trin)
- DEF-04: the no-key message repeats "understudy" after the `understudy:` prefix. (Smith)
- `--quiet` to drop the per-step stderr lines. (Smith)

## From Sprint 17

- Investigate net spending ($433k YTD) and paired transfer legs ($519k): check whether card-payment and transfer legs are counted as spending. (Trin, Smith)
- Done in Sprint 18: Node DuckDB client and `probe-etl` removed; Python is linted with ruff. (Tank, Trin)
- `judge-trace` target is missing, so Trin could not audit judge traces. (Trin)
- 270 merchants went to review: let the owner confirm them and feed the choices back. (Cypher)
- Port the rest of understudy to Python (epic still to frame). (Cypher, Morpheus)

## From Sprint 19

Everything above this heading about the old player (watch page, dashboard, process/http/page/mcp targets, `--steps`, hooks) belongs to code deleted in Sprint 19 (ADR-0045); keep only what carries over to the rebuild.

- Slice B of the epic: translate the old examples into the new model (the evening example with a seating subsketch), or delete them; delete `schema/sketch.schema.json`, the old `examples/`, `seed/` and `docs/design/DASHBOARD.md`'s old-model text when each is replaced. (Cypher, Morpheus)
- Slice C: rebuild the dashboard and watch page over the run event stream (`events.jsonl`) and the new model; the layout needs an elkjs replacement. (Morpheus, Neo)
- Slice D: delete the remaining Node (launcher, `package.json`, eslint, `node:test`) and rename nothing: the commands are already `understudy run` and `check`. (Tank)
- Joint rows: a recipe on two options at once (large and oat) needs joint decider rows; the blend is per dimension today. (Morpheus)
- `on_empty: walk_away` for a sketch that should end successfully with nothing, needed by the evening example. (Neo)
- MCP and HTTP source kinds behind the same `describe`/`read` interface; capture and replay already apply to them. (Neo)
- A source read several times with different params in one run (replay keeps one sample per source). (Neo)
- Numeric outcome dimensions as discrete steps (`{ range: [0, 3], step: 1 }`). (Morpheus)
- Fetching the Almanac text instead of a pasted file; check its terms of use first. (Cypher)
- A way to confirm and feed back the 270 ETL merchants that went to review, and the net spending check from Sprint 17. (Cypher, Trin)
- `judge-trace` make target is missing; add it or drop the audit step. (Trin)
- Run the full test suite, not only the focused files, at every phase gate: a new fixtures folder broke a helper that only the full run touched. (Trin)
- Name captures more kindly in messages: `weather_change.weather_change` (sketch.source) reads oddly. (Smith)

## From the sprint 20 retro (2026-10-30)
- 1,706 of 5,074 household records are in category review (34%); measure per merchant, then tune the placement question. (Cypher)
- Net spending $433,762 is still suspect (Sprint 17's open item); trace what inflates it. (Neo)
- Replay of a captured household run is untested; fold reducers other than `concat` do not exist. (Neo)
- Confirm with the owner: `amex_account` required, no rubric check when naming a category, the offered-categories rule. (Cypher)
- Slice C (dashboard and watch page over `events.jsonl`) and slice D (delete the last Node) of `docs/sprints/EPIC_PYTHON_PORT.md`. (Morpheus)

## From the sprint 21 retro (2026-11-01)
- Python-port epic complete; Node is gone. See `docs/sprints/RETRO_SPRINT21.md`.
- Console extras only if asked: start a run from the page, view a run's YAML, page the printer for very long runs. (Cypher)
- `page.js` has no automated test; add a Python-driven browser check only if it starts to hurt. (Trin)
- Carried from Sprint 20: the 1,706 category-review records, the $433k net spending, replay of the household run.

## From the sprint 22 retro (2026-11-01)
- Sprint 23 "see and drive the machine" (UND-81 richer events, then diagram, pause and step, replay of a log, decision detail) and Sprint 24 (YAML editor; typed inputs if wanted): `docs/sprints/OLD_VERSION_PARITY.md`. (Cypher)
- Act on the expiries: SEC-002 by 2026-12-01; SEC-005 by 2027-01-30 or add TLS flags. (Switch, owner)
- (Done 2026-11-02: runs now live in `.understudy/runs`, outside `build/`.) A pre-Sprint-22 run shows "-" for fields it never recorded: say "not recorded". (Tank, Neo)
- Launcher: the lock is held while a sketch is checked; a console restart forgets the children it started. (Neo)
- Tune the household placement questions with the 481-of-932 unsure reads; the $433,762 net spending; replay of the household run. (owner, Neo)
- Reconcile the PLAN template's phase size; sync `_template_PRD.md` into bobp. (Bob)

## From the sprint 23 retro (2026-11-02)
- Done in Sprint 23: the review pile (list plus pins), the net-spending figure (Ridgewood to the cent), the run's story (UND-81). Owner decisions 4-8 in `docs/sprints/OWNER_DECISIONS_SPRINT22.md`.
- Card-side labels: relabel in Monarch ("Food & Dining: Credit Card Payment", "Transportation: Transfers") or widen the transfer rule; today 169 positive records ($240,596) outside Ridgewood count as refunds or credits. (Owner, then Neo)
- Unmatched Amex rows show as accounts named by Amex number; name them for their card. (Neo)
- A pinned category must match the export's spelling exactly (one has a trailing space); ignore edge spaces and case, or say the exact spelling. Two pins for one merchant keep the first: check it. (Neo)
- A console button that turns a `review.jsonl` line into a pin. Named merchants have no runner-up in `review.jsonl`. (Smith, Cypher, Neo)
- Sprint 24: typed inputs (the owner wants them: dial, faders, stepper, switches), the YAML editor, and now that the story exists, the statechart diagram, pause and step, replay of a log and decision detail: `docs/sprints/OLD_VERSION_PARITY.md`. (Cypher)
- The browser check takes 63 seconds, so it is not a release gate (owner rule: only if it takes seconds). (Trin)
- Act on the expiries: SEC-002 by 2026-12-01 (still accepted); SEC-005 by 2027-01-30. (Switch, owner)
- (Owner, 2026-11-02, decision 9, Sprint 24) Widen the transfer rule to the card-side labels, replacing "relabel in Monarch" above, and add a spending-by-category summary so the owner sees what the money goes on. Check first whether "Transportation: Transfers" are ride transfers (spending) or money moves. (Cypher, Neo)

## From the sprint 24 retro (2026-11-02)
- Done in Sprint 24: card payments out of income and spending (label or link), the spending list (file and console), typed inputs (declared and drawn), the statechart (laid out and drawn). Owner decisions 4 and 9.
- Remove the dead theme styles left from the old console (`.dial-option`, `.switch`, `.fader`, `.stepper`, `.channel`, `.drawer`). (Neo)
- The spending list's `Refund` category is negative and some of the owner's groups read oddly ("Shopping & Retail: Restaurants & Dining", "Food & Dining: Insurance"); purchases under a card-side label (Depop, Soho Deli, Levy Restaurants) count as transfers until relabeled. (Owner)
- The readability check flaked once on `.stage-lamp` (Steampunk dark); measure it with the glow held still. (Trin)
- `evening`'s description repeats "Values you can set: --with ..." now that the console shows its inputs. (Cypher)
- Sprint 25: step, pause, resume and `run --watch`; replay of a finished run from its log; decision detail; the YAML editor. (Cypher)
- The browser check takes about 104 seconds, so it is not a release gate (owner rule: only if it takes seconds). (Trin)

## From the sprint 25 to 27 retros (2026-11-03)
- Details are in `docs/sprints/RETRO_SPRINT25.md`, `RETRO_SPRINT26.md` and `RETRO_SPRINT27.md`. Done: allocation of payments to charges and spending from the tool's categories (25), pause, step, replay and decision detail in the console (26), the test pyramid: gate 96 s to 36 s (27).
- Browser suite to 90 s: merge page tests that share a page, or accept about 108 s. (Trin, owner decides)
- Pins for the own-account merchants (Ridgewood Savings Bank and others) and the $20,000 "Deposit"; work down `review.jsonl`. (Owner)
- Venmo and Zelle histories, matched to their bank debits with the `link` stage's business-day logic. (Cypher, Neo)
- Make the Monarch `Category` optional; write `open_balance` 0 when there is none. (Neo)

## From the sprint 28 retro (2026-11-05)
- Done in Sprint 28: a sketch is a play (stage, scene, beats, Jev beat, calls that bind a stage); outputs byte-identical on real data. `docs/sprints/RETRO_SPRINT28.md`, ADR-0061, `docs/PLAYS.md`.
- **Sprint 29 (owner, decision 39): show the scene diagram and step through a play**, built on beats and scenes. (Cypher)
- Rename the engine's internals to the play words and remove `engine_view`'s translation (`Play.sources`/`sinks`/`machine`, a state's `then`, the action parameter `source` to `from`); rename the console API's `sketch`/`stage` JSON keys. (Neo, Morpheus)
- Rename the `test_sketch_*.py` files to `test_play_*.py` and the coffee fixture's flow beats to roles. (Neo)
- A test that the household's stand-ins still match what `categorize_merchant` really writes. (Trin)
- A play editor in the console (was the YAML editor, UND-86). (Cypher)
- Act on the expiries: SEC-002 by 2026-12-01; SEC-005 by 2027-01-30. (Switch, owner)

## From the sprint 29 retro (2026-11-05)
- Done in Sprint 29: the whole-play diagram, the plan of a picked play, start held and hold before a beat, and a step view with what each beat read, made and wrote. `docs/sprints/RETRO_SPRINT29.md`, ADR-0062.
- A big play (household: 152 nodes) is a tall picture; fold or filter it (only the flow, only one beat's neighbors) if the owner finds it hard to read. (Cypher, owner)
- Step into a called play's beats, and hold before a beat that waits to be read (both left out of Sprint 29). (Cypher)
- `events.jsonl` doubled (594 KB to 1.06 MB for the real household run): trim `made` for beats nobody reads, or compress, if it matters. (Neo)
- The console API keys `sketch`/`stage`, the `/api/sketches` route and the controls' `sketch-*` names still use the old word; rename with the engine's internals. (Neo, Morpheus)
- Run a small test of hold-at-beat on the household play itself with the Jev double (only the scratch play and coffee were exercised live). (Trin)

## Found and not fixed in Sprint 33 (2026-12-25; source `docs/sprints/CLOSEOUT_SPRINT33.md` section 4)
- `stages_pair` date stages raise `TypeError` on a `None` date. (Neo)
- `categorize_merchant.yaml` checked alone, without values, crashes with a StrictUndefined JSON `TypeError` instead of a message. (Neo)
- An each-row child load re-parses its YAML (about 36 ms a row; about 5% of household test time). `DESIGN_SPRINT33_EACH_LOAD.md` says leave it. (Morpheus)
- `household.yaml` is parsed 5 times (830 ms) in the 28 household tests, from `load_checked` and others; the cause is not traced. (Neo)
- via keeps symbols of deleted files; the Makefile deletes `.via/index.db*` first. Re-check on via 0.3.0; no via request is recorded in the repo. (Tank)
- Low bug (Smith, 2026-12-25): a date the play cannot read (for example non-English text after the English-only change) is silently skipped with exit 0 and no summary line, though the play comment promises "to be reported". Suggested fix: a summary line "N rows had an unreadable date". Owner decision pending. (Neo)
- Owner questions still open: UND-124 (no further change to the remaining path-does-not-exist tests: YES or NO), whether to untrack `junit.xml`, and the silent-date decision above.

## Found during Sprint 34 (2026-12-27)
- `ResourceWarning` from unclosed pipes in `Launcher.start` (`src/dashboard/runs.py:191`), seen in `tests/python/test_launcher.py`. Not part of Sprint 34; fix by closing the child's pipes when the launcher stops it. (Neo)

- Sprint 34 closeout backlog, one file each under `agents/tasks/backlog/`: BL-1 confine a written file's `path` to the run folder (Neo, L1); BL-2 refuse redirects in `threats.py` so the NVD key never leaves (Neo); BL-3 reword the "no choices" message (L1); BL-4 skip Jev chain placement when nothing is to patch (L2); BL-5 name `--with hosts`, not `stage.hosts` (L1); BL-6 plain empty-replay message (L1); BL-7 two wording fixes (L1); BL-8 restore the `NEAREST_FROM=1000` guard in the validate timing test (L1).

## Console UX pass (owner, 2026-11-06, on seeing the console; Smith to lead, Neo to build; decision 44)
**Status 2026-11-06: all of the items below are done** (Sprints 30 to 32 and the fixes after them): no login; file boxes say whether they may be left empty; Replay lists only the picked play's captured runs; one diagram that follows the last choice; a one-row rack; three columns on a desktop with browser tests at six widths; a big play folded to its flow; the plays as buttons under the header; the beat tube replaced by the beat box. They stay here as the record of what was asked. What is still open is in the later sections ("From the sprint 29 retro", the Sprint 32 retro) and the queued request at the end of this section. The list as asked, in the owner's order:
- **One diagram, not two.** The picked play's plan (start panel) and the chosen run's diagram (run view) are the same picture. Keep one, in the run view, that follows the last choice: a run tab shows that run (current beat lit); picking a play in the start panel shows its plan, where clicking a beat sets the hold. The start panel keeps only controls, full width. (Owner asked "why two diagrams?")
- **The run rack takes four rows** for about 30 runs, mostly "unreadable" ones from before Sprint 28 or 29. Collapse the unreadable group (or hide it), show the newest few, and keep the rest one click away.
- **The run view is a tall, cramped column:** the printer leaves a large empty block above its lines; the diagram, step view, gauges and summary stack down the right. Use the desktop width (diagram and step view side by side; the printer's height follows its content).
- **Zoomed out the page was unusable** (owner screenshot at about 25%): check the layout at common desktop widths (1280, 1600, 1920, 2560) and at browser zoom 50 percent, and keep phones working (narrow is fine).
- **Big plays:** done in Sprint 31 (flow view above 40 nodes, a button for everything). Left: show one beat's neighbors; the fan of read arrows from the files in household's flow view is wide.
- Add a browser test for each width above, so a layout change cannot undo it.
- **Queued by the owner, 2026-11-06 ("need a way to change the play"):** a way to change a play from the console. Not yet specified; to ask the owner before planning: edit the play's own file (the play editor already in this backlog, UND-86), change a beat's `with` values from the diagram, or something else (pick a different play is already the Play select). (Cypher, Smith)
