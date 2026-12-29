# Phase 4: Scoring (UND-128)

**Goal**: Each patch carries the dollar risk it removes, the dollar cost to apply it, and their difference, with every default and gap named in the notes.

## Acceptance criteria

- UND-128 AC1-4: impact is the sum of loss values of the workloads on the node (0 with none); `risk_removed = round(P * I, 2)` with the patch's CVEs combined as `P = 1 - product(1 - L)` so a two-CVE patch never exceeds the node's impact; `patch_cost` is downtime reduced by replicas plus a reboot only for a source on the reboot list; `score = risk_removed - patch_cost`, and a negative score still appears.
- ARCH section 6 worked example reproduced by tests: `risk_removed 400.00`, `downtime 43.75`, `score 356.25`, and the two-CVE patch at `616.00`.
- UND-128 AC5-7: a workload with no loss is counted at `default_loss` and named in the notes; a node with no costs row and no `default` row is costed from the props and named; the notes also name a node in the controls, workloads or costs files that is not in the package export, a node with no workloads and a node with no controls; a negative or non-numeric loss, cost or replica value is refused with every other input error before the run starts; two patches on one node each carry a full reboot cost.
- Smith nits 3 and 6: the reboot list is an owner-editable file `examples/farm/reboot_packages.csv` (declared as a tenth stage file, approved at plan review); the labels of `hours_per_patch` and `reboot_cost` say they apply "for nodes with no costs row".
- Gate tasks: `bobp make check` green; commit `Phase 4: ...`.

## Constraints

- Tests small: the replica pair, the two-CVE cap and the two-patches-one-reboot case each on a few invented rows. Output is still JSONL (the report is phase 5).

## Dependencies

- Phases 1 and 3 committed.
