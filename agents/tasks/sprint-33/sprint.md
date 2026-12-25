# Sprint 33: Test quality

- **Goal**: The suite tells the owner more: the 45 missed statements in five named files get tests that assert the message a person would see; the two slowest tests are explained; the household and taxonomy/pins tests are audited and share setup only where safe. Time is recorded, not chased. No production change.
- **Tier**: Tier 2. **Points**: about 12.
- **Branch**: `sprint-33`
- **Status**: Complete, launched 2026-12-25; branch committed (phases 0-5), not merged or pushed. See `docs/sprints/CLOSEOUT_SPRINT33.md` and `docs/sprints/RETRO_SPRINT33.md`.
- **Plan**: `docs/sprints/STORY_ARCH_SPRINT33.md` (approved; UND-121..124).

## Rules binding every task

- Levels: L1 review or gate, L2 well-bounded change, L3 judgment or new cases, L4 cross-cutting.
- Keep every distinct assertion; no coverage loss (floor: 659 tests, 98%, 79 missed).
- No production file is edited. A new test that exposes a bug stops the task and is reported to the owner with the failing case.
- Smelly-assert count stays 0. Edit/Write tools only for file changes.
- A line is left uncovered only with the attempted input recorded and Morpheus's agreement.
- Per coding phase: Neo impl (tests first), Trin UAT, Switch security review, Morpheus review, then one commit `Phase <N>: <summary>` (SDLC section 6 flow step 6). Gate: `bobp make check` green.
