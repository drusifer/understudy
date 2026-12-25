# Bob State

## Context
- 2026-12-25 session (Bob as conductor): the owner asked to use the via coverage tool on the tests, then `/sprint` the cleanups. **Sprint 33 (Tier 2, testing quality) is complete and committed on branch `sprint-33`; NOT merged to main, NOT pushed.** Head `64a7e0b`; phases `d389554` (0), `5a68c1f` (1), `7c1274e` (2), `88cc5f9` (3), `066740a` (4), `e73bc3c` (5). Tree clean. `bobp make check`: 689 tests OK.
- Result: missed statements 79 -> 41 (99%), flagged tests 30 -> 15, smelly asserts 9 -> 0, test time 65.4s -> 49.8s. Facts: `docs/sprints/CLOSEOUT_SPRINT33.md`, `RETRO_SPRINT33.md`; chat archived as `agents/chat_archive/CHAT_SPRINT33.md`.
- Production changes (3): `languages=["en"]` at both dateparser call sites (non-English dates no longer parse), `seen` guard in `loader.unused_variables` (self-calling play no longer RecursionError), dead `on_empty` branch + `ON_EMPTY` removed. Everything else tests/docs/Makefile.
- Makefile `test-coverage` is one step now: delete `.via/index.db*`, pytest with `--cov-context=test`, `via coverage report` (via 0.3.0's CLI dropped `import-contexts`; `report` re-indexes itself). The rm is a workaround for via keeping symbols of deleted files.
- OWNER RULES learned this session (saved in memory): fail fast and fix the cause or ask, never work around ([[fail-fast-fix-root-cause]]); tests small and minimal: profile with a tool before explaining slowness, no caches, no production change for test speed except bugs/dead code/seams, many little tests, fakes OK if the real object is tested once, KISS ([[tests-small-and-minimal]]); Edit/Write tools only for file changes (personas slipped repeatedly: Morpheus, Mouse, Oracle, Smith: put it in every brief).
- Workflow facts: board is per-task files under `agents/tasks/sprint-33/` (migrated from legacy single file; `bobp handoff <persona> <ids>` works). Subagents are spawned per task; the brief says to run `bobp handoff <persona> <ids>` themselves. Never run two instances of one persona; never overlap a clean rebuild with test runs.
- Older (2026-10-22): evening example real-data research (TMDB + OMDb keys) paused awaiting owner; see git history of this file.

## Current Task
- Status: Sprint 33 launched; waiting on owner decisions.
### Progress
- [x] Sprint 33 phases 0-5, closeout (Tank, Neo, Trin, Oracle, Smith, Mouse retro, Cypher launch), chat report.
- [ ] Owner decisions below.

## Next Steps
1. Ask the owner, ONE question at a time, in this order: (a) UND-124: accept "no further change" for the remaining slow path-refusal tests? (b) `junit.xml` is tracked and rewritten by every coverage run: untrack + `.gitignore`? (c) silent unreadable date after English-only dates (`2 janvier 2026` skipped, exit 0, no message): add a summary line "N rows had an unreadable date"? (d) merge `sprint-33` into `main` and push: only via `bobp make push MSG="..."` (SDLC section 6), only when the owner asks.
2. Backlog (docs/BACKLOG.md, "Found and not fixed in Sprint 33"): None-date TypeError in `stages_pair` date stages; `categorize_merchant.yaml` checked alone crashes with a StrictUndefined JSON TypeError; each-row child YAML re-parse (~36ms/row, leave); `household.yaml` parsed 5 times in a whole run (cause not traced); via stale symbols (owner is filing a via request; re-check whether the new via fixes it, then drop the `rm` in the Makefile).
3. Check ADR-0066's rejected options in `docs/DECISIONS.md` (Oracle reconstructed them; Morpheus should confirm).
4. Process proposals from the retro: block a phase commit while its Switch/Morpheus tasks are unticked; carry the owner's testing rules in every brief; print `via --version` in `test-coverage`.
5. Older open thread: evening real-data example (owner obtains TMDB and OMDb keys), Sprint 16 ETL per `agents/morpheus/state.md`.
