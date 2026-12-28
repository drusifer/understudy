# Phase 3: Chain and controls (UND-127)

**Goal**: Each CVE is placed on a chain of ATT&CK tactics, the node's controls along the chain give a pass chance, and likelihood per node and CVE follows; Jev chooses only among listed chains.

## Acceptance criteria

- UND-127 AC1-3: a rules table maps the CVSS words (attack vector, complexity, privileges, interaction) to an ordered chain; the best control maturity per node and tactic is taken from `controls` via `mitigations`; pass chance falls as controls on more tactics improve (a test pair: a mature control on the first tactic gives a lower likelihood than none).
- UND-127 AC4-7: `choices.csv` always wins; a single rule reading is placed without Jev; an ambiguous CVE (more than one reading, or no rule row) is asked of Jev once from the listed chains only; a CVE with no threat row is not asked; tests use a judge double (ADR-0006); a failed Jev read fails the run; a missing replay capture says "do a live run first"; `notes.txt` data names each Jev-placed CVE with the options offered and the one chosen, and the summary count is available.
- UND-127 AC8-9: a node with no controls entry scores maturity 0 and is named in the notes; a maturity outside 0 to 1 or a mitigation not in `mitigations.csv` is refused with every other input error before the run starts.
- Starter `mitigations.csv` and `chain_rules.csv` ship under `examples/farm/`, marked as starting points to edit.
- Gate tasks: `bobp make check` green; commit `Phase 3: ...`.

## Constraints

- Jev receives only the CVE id, its CVSS vector, its public advisory summary and the listed chains (ARCH section 2); never a host, workload, loss or control value. Jev never writes a tactic or a sentence (ADR-0013).
- No Jev call in any test (ADR-0006).

## Dependencies

- Phases 1 and 2 committed.
