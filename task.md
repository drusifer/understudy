# Task Board: Sprint 34, the farm vulnerability play

Index only. Tasks are files under `agents/tasks/`; each task's checkbox in its own file is the only
completion status. Run `bobp tasks` to print the board. Recipients read their assigned task files,
not this index or other tasks.

```bobp-board
{"version": 2, "sprint": "sprint-34"}
```

## Phases

- `phase-0-sdlc`: SDLC gate (S34-0.1)
- `phase-1-patches`: `map.sql`, `map.debian_rank`, declared validation, the patch list (FW-1, FW-3, UND-125)
- `phase-2-threats-unpatchable`: threat join and the unpatchable list (UND-126a, UND-130)
- `phase-3-chain-controls`: attack chain, controls, likelihood, Jev placement (UND-127)
- `phase-4-scoring`: risk removed, patch cost, score (UND-128)
- `phase-5-report`: `format:`, `say`, the ranked report (FW-2, FW-4, UND-129)
- `phase-6-finish`: the fetch script, fixtures, end-to-end test, guide (UND-126b, UND-131)
- `phase-7-closeout`: Sprint closeout (tasks S34-C.1 to S34-C.6)

Sprint 33's board is in `agents/tasks/sprint-33/` and its pre-migration file at `docs/sprints/TASK_sprint-33.md`.
