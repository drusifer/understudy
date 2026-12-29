# Agent State

Keep this working-memory file current. Preserve exactly these three top-level sections; see the
State Management Protocol in `.agents/skills/bob-protocol/SKILL.md` for entry and exit steps.

## Context
- **Recent decisions:** Sprint 34 Gate 1 (stories) approved on re-review after nine findings were fixed; Gate 2 (ARCH_SPRINT34, ADR-0068..0071, decisions 16-20) approved. Phase 5 review S34-5.6 passed with four non-blocking nits.
- **Key findings:** Open nits for the real-play check: (1) summary omits the unpatchable.jsonl count; (2) money shown with mixed decimals; (3) blank epss vs notes 0.0001; (4) limit line is one long sentence; (5) bad `--with` names and bad `today` format must be rejected with a message (not touched by phase 5). Landed already: real file names in messages, `chain` column is the worst CVE's, reboot list as CSV, "worth patching: N (ranks 1 to N)" with both limits in the guide, prop labels "for nodes with no costs row". Open low bug with Trin: French date silently kept as day=None kind=invalid.
- **Important notes:** Repo is public; no real names/accounts/addresses in files or output. Never print the TypeSafe key (`~/.config/understudy/typesafe.env`); live runs approved by the owner 2026-12-29. Full Gate verdicts are in `agents/CHAT.md` and `docs/sprints/`.

## Current Task
- **Status:** In progress
- **Assigned to:** Smith
- **Started:** 2026-12-29
- **Description:** S34-C.3 sprint-close real-play check of the farm play.
- **Progress:** Gates 1 and 2 and S34-5.6 done. C.3 not started.
- **Blockers:** None.
- **Consultations:** None

## Next Steps
- **Immediate next action:** Run `examples/farm/farm.yaml` with `--replay=examples/farm/sample/replay` and `--with today=...`, and check nit 5 along with nits 1 to 4.
- **Waiting on:** Nothing.
- **Planned work:**
  1. Also run: bad inputs with several problems at once (exit 2, all listed), no key / no capture refusal, nothing-to-patch, unknown `--with` name, bad `today` format.
  2. Check messages are clear and honest; file usability bugs with `*user bug`.
  3. Post the verdict with `bobp chat` to Mouse and Cypher (`*user approve` or `*user reject`).

---
*Last updated: 2026-12-29*
