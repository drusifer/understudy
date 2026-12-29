# Sprint 34 User Stories: The farm vulnerability play

*   **Planning Size**: 31 points (story 19, platform 12), six phases (Tier 1 planning; phases in `ARCH_SPRINT34.md` section 10)
*   **Branch**: `sprint-34`
*   **Source**: owner, 2026-12-25 to 2026-12-27, decisions 1-20 in `docs/sprints/OWNER_DECISIONS_FARM_PLAY.md` (closed; nothing here re-opens them)
*   **Status**: Revised after Gate 1 (rejected once, nine findings fixed) and after the architecture's platform decisions 16-20; Complete 2026-12-29 (Gate 2 passed, all phases delivered, Smith S34-C.3 approved; launch decision with the owner)

## Goal

The owner can run one play over files describing the Raspberry Pi k3s farm and get a ranked list of patches: each is one source package on one node, scored by the risk it removes minus what it costs to apply, in relative dollars. Reading down the list gives the minimum set of patches for the maximum risk reduction, with a running total and the break-even row marked, so the owner draws the line. CVEs with no fix are listed apart. This matters now because the package export and the Debian advisories already exist (`examples/farm/collect.sh`, `examples/farm/advisories.py`) and nothing yet turns them into a decision.

Risk follows FAIR. Likelihood is public threat frequency (EPSS, CISA KEV, the NVD CVSS vector) set against the maturity of the controls the node has along an ATT&CK-tactic chain of attack, the controls named by ATT&CK mitigations. Impact is the loss value of the workloads on the node (the workloads on k3s are the assets; the Pis are the attack surface). Patch cost is downtime, reduced by redundancy, plus any reboot. Rules map the CVSS vector to tactics; Jev chooses among listed options only where the rules leave more than one reading, and never writes text. Debian's own urgency is ignored.

## Assumptions made for the owner

* **Inputs are plain files.** The play reads files and does not know how they were made; the sprint's fixtures are small invented files (hostnames like `pi-a`, workloads like `web`, CVE ids like `CVE-2099-0001`). The repo is public, so no real host, account or address appears in any tracked file.
* **Relative dollars are plain numbers** the owner writes next to each workload (loss value) and each cost (downtime per hour, reboot). The unit is "dollars" only so the numbers compare; they need not be accurate (decision 9). No ranges, no Monte Carlo.
* **Control maturity is a number from 0 to 1** per ATT&CK mitigation, per node (0 = absent, 1 = fully effective). A node with no entry for a mitigation counts as 0, and `notes.txt` says so (never the report) rather than guessing.
* **Likelihood per CVE** = threat frequency (from EPSS, raised to a floor when the CVE is in KEV) times the chance the attack gets through every tactic in its chain (the product of one minus each tactic's best control maturity on that node). The exact formula is Morpheus's; the story fixes only the behavior in the criteria.
* **Redundancy is a count of replicas** per workload. A patch that restarts a node costs less downtime when its workloads run elsewhere too; how much less is Morpheus's formula.
* **A small script fetches the public threat data** (EPSS, KEV, NVD vectors) into one file, in the style of `advisories.py`. It is its own task (UND-126b), in the last phase, and can slip without blocking the play. It is public-network only and touches no Pi.
* **`advisories.py` stops emitting `urgency`** (decision 13), a small change inside phase 1.
* **A tactic the rules cannot choose is asked of Jev as a choice from the list** of chains in the owner's rules table. A run needs a Jev key or a replay capture to start, as any play with a Jev beat does (decision 20); a Jev read that fails fails the run. Nothing is marked or guessed. The owner's `choices.csv` (column `chain`, which must name a chain listed in `chain_rules.csv`) always overrides, and a CVE listed there is never asked.
* **A CVE with no threat row** has no vector, so no chain and no control credit (its pass chance is 1); a note in `notes.txt` says so. It is never asked of Jev.
* **Input validation is declared, not written.** Each input file declares its columns on the stage (type, required, range, reference to another file). The files are checked before the run starts; every problem from every file is printed together, one `understudy:` line each naming file, line and field, and the run exits 2 and writes nothing.
* **The run summary is printed by a `say` action** as `name: value` lines (UND-129.9).
* **Reboot rule.** A patch costs a reboot when its source package is listed in `reboot_packages.csv` (one column, `source`; an owner-editable table with a starter: `linux`, `raspi-firmware`, `systemd`, `glibc`).
* **Props** the owner may set, each with a default: `kev_floor`, `unknown_epss`, `window_days`, `default_loss`, `hours_per_patch`, `reboot_cost`, `stale_days`. The date for staleness, `today`, is passed as `--with today=YYYY-MM-DD` (left out, the calendar date is used).
* **Four platform additions** are approved (decisions 16-20): `map.sql` and `map.debian_rank`, `format:` on written files, declared `columns:` validation, and the `say` action kind.
* **One run-notes place.** Every default applied and every input found missing is written to `notes.txt` in the run folder and summarized on screen at the end (counts, and the file's path). The report file carries only the 16 fields, never notes. Each note names the CVE, node or workload it concerns.
* **The report file is a flat, spreadsheet-friendly table:** `report.csv` (the owner approved the row's fields, not a format), plus a readable plain-text table `report.txt` of the same rows. `chain` is one plain string of tactics joined with ` > `, and the list fields (`cves_fixed`, `workloads_exposed`) are one plain string joined with `; `. The 16 field names stay exactly as approved.
* **Per-patch costs are a known limit.** Each patch is costed on its own, as if applied alone. Patches to one node applied together would share one reboot and one downtime window, so the total cost of a set is overstated; the owner reads the cumulative column knowing this, and the guide and the run summary say so (UND-131).

## The input files (all small, owner-written, one row per line)

Fixtures and starter files use invented values only (`pi-a`, `pi-b`, `web`, `CVE-2099-0001`).

Each file's columns are declared on the play's stage; the declaration is the contract and the guide lists the same.

| File | One row per | Declared columns |
|---|---|---|
| `hosts.jsonl` (from `collect.sh`) | installed package | `host`, `package`, `source`, `version`: text, all required |
| `advisories.jsonl` (from `advisories.py`) | CVE and source package | `cve`, `source` required; `status` one of `open`, `resolved`; `fixed` text (null while open); `summary` text. `urgency` is never read |
| `threats.jsonl` (`threats.py`, UND-126b) | CVE | `cve` required, unique; `epss` number 0 to 1; `known_exploited` true/false; `cvss_vector` text (its shape is checked in the play, UND-126 AC5); `as_of` date |
| `workloads.csv` | workload on a node | `workload`, `node` required; `loss` number, at least 0 (blank = default loss, with a note); `replicas` whole number, at least 0 (blank = 0, with a note) |
| `controls.csv` | control on a node | `node` required; `mitigation` required and listed in `mitigations.csv`; `maturity` number 0 to 1, required |
| `reboot_packages.csv` (starter shipped, owner may edit) | source package that needs a reboot | `source` required |
| `costs.csv` | node | `node` required, unique (a row named `default` applies to the rest); `downtime_per_hour`, `patch_hours`, `reboot_cost` numbers, at least 0 |
| `mitigations.csv` (starter shipped, owner may edit) | mitigation and tactic it covers | `mitigation`, `tactic` required; `name` |
| `chain_rules.csv` (starter shipped, owner may edit) | CVSS vector reading | `attack_vector`, `complexity`, `privileges`, `interaction` (a word or `*`); `chain` required (tactics joined by ` > `) |
| `choices.csv` (optional) | CVE the owner placed by hand | `cve` required, unique; `chain` required and listed in `chain_rules.csv`; used before Jev is asked |

**Files written** declare their format on the stage, never inferred from the file name: `report.csv` is `csv`, `report.txt` is `text` (an aligned table), `notes.txt` is `text` (columns `about`, `note`), and `unpatchable.jsonl` is `jsonl`. The report keeps its 16 field names.

Tactic names are ATT&CK enterprise tactic short names in kebab case (`initial-access`, `execution`, `privilege-escalation`, ...).

**Maturity anchors (0 to 1):** 0 = the control is not there; 0.25 = it exists but is partial or unmonitored; 0.5 = in place on most of the node, known to have gaps; 0.75 = in place everywhere and checked now and then; 1.0 = in place everywhere, checked, and tested against attack.

**Starter data:** the story ships a starter `mitigations.csv` (a small ATT&CK mitigation-to-tactic table covering the mitigations a Debian Pi farm would plausibly have, such as updates, network segmentation, privileged account management, application isolation and sandboxing, audit, execution prevention) and a starter `chain_rules.csv`, both marked as starting points to edit, plus small invented `workloads`, `controls` and `costs` files that make the examples run.

---

## UND-125: Find the patches that are due, one source package on one node
**Points:** 3 · **Owner:** Neo · **First:** yes (everything else reads its output)

**As the** farm owner,
**I want** the play to find, for each node, every installed source package that is behind the fix for a known CVE,
**so that** each candidate patch is one source package on one node, upgraded to the highest fix it needs.

### Acceptance Criteria
1. Given the package export and the advisories, the play produces one patch for each (node, source package) that has at least one CVE with a fixed version higher than the installed version, with `from` the installed version and `to` the highest fixed version among that package's CVEs on that node.
2. A package whose installed version is at or above every fixed version produces no patch.
3. Two nodes with the same source package get two patches, one each, with their own `from`.
4. Each patch lists the CVEs it fixes (`cves_fixed`: the ids sorted and joined with `; `; "count" means the number of ids, not a field) and no CVE that its `to` version does not fix.
5. Versions are compared by Debian version rules (for example `3.5.5-1~deb13u1` is above `3.5.4-1~deb13u1`; an epoch outranks everything), checked by a test that includes a tilde and an epoch case. The Debian order comes from the platform's `map.debian_rank` (python-debian), not hand-written code.
6. A CVE with no fix (`open`, no fixed version) produces no patch; it is passed on to the unpatchable list (UND-130), not dropped.
7. Failure: an advisory that names a source package no node has installed is ignored silently. A package export line missing its source or version is refused before the run starts, together with every other input error, listing each (file, line, field), and nothing is written. (This is the input-error rule: all problems at once, never just the first.)
8. `examples/farm/advisories.py` no longer writes `urgency`, and its docstring and tests say so.

---

## UND-126: Join public threat data to each CVE (UND-126a, the play part)
**Points:** 1 · **Owner:** Neo · **Needs:** UND-125 (phase 2; the sample threat file is hand-written, so the script is not needed)

**As the** farm owner,
**I want** each CVE in play to carry its public threat frequency,
**so that** "how likely is this to be attacked" comes from public data and not from Debian's own urgency label.

### Acceptance Criteria
1. Each CVE carries its EPSS score, a `known_exploited` flag from KEV, and its CVSS vector, all read from the threat file.
2. A CVE in KEV is marked `known_exploited: true` and its threat frequency is at least the KEV floor (a prop with a default), even when its EPSS is lower.
3. Debian `urgency` is not read anywhere: a fixture whose urgency disagrees with its EPSS ranks by EPSS.
4. A CVE with no row in the threat file is listed by id in `notes.txt` and scored with the lowest threat frequency, never silently as zero risk and never as a crash; its report row has an empty `epss`.
5. A threat row with an unreadable EPSS (not a number from 0 to 1, checked by the declared columns) is refused before the run starts, together with every other input error, listing each (file, line, field), and nothing is written. The shape of the CVSS vector (v3.0, v3.1 or v4.0, with attack vector, complexity, privileges and interaction) is checked by a `map.sql` beat in the play, not by a declared column check (DuckDB's regex engine runs in linear time); a bad vector fails the run, and the message names the CVE and the value.
6. The threat file's rows carry the as-of date; the run summary prints the oldest as-of date, and `notes.txt` flags a threat file older than the `stale_days` prop (default 7).

---

## UND-126b: The threat fetch script
**Points:** 2 · **Owner:** Neo · **Needs:** UND-126 (phase 6; may slip, and the guide then says the script is pending)

**As the** farm owner,
**I want** one script that writes the threat file for my advisories,
**so that** I do not assemble EPSS, KEV and NVD data by hand.

### Acceptance Criteria
1. The fetch script is `examples/farm/threats.py <advisories.jsonl> > threats.jsonl`: it reads the CVE ids from the advisories file (the same input `advisories.py` writes), fetches EPSS, KEV and the NVD vector for them, and writes one row per CVE with the as-of date. It follows `collect.sh`'s convention: exit 0 on success, exit 1 if any source could not be read (naming it on stderr, and no partial file is mistaken for whole: the file is written only on success), exit 2 on a usage error. Its tests run on saved sample responses, not the network.
2. EPSS is fetched in batches, KEV as one file, and NVD one CVE at a time, throttled; an optional `NVD_API_KEY` in the environment raises the NVD rate limit. A source that fails is named on stderr (criterion 1).

---

## UND-127: Map each CVE to an attack chain and the controls along it
**Points:** 4 · **Owner:** Neo · **Needs:** UND-125, UND-126

**As the** farm owner,
**I want** each CVE placed on a chain of ATT&CK tactics, with my controls applied along it,
**so that** a CVE the node is well defended against counts for less than one it is not.

### Acceptance Criteria
1. A rules table (data in the play, editable by the owner) maps the CVSS vector's attack vector, complexity, privileges and user interaction to an ordered chain of ATT&CK tactics (for example a network, no-privilege, no-interaction vector gives an initial-access tactic first). The report shows the chain per patch (`chain`).
2. For each tactic in the chain, the node's best control maturity against that tactic is taken from the controls file (mitigations named by ATT&CK mitigation ids and names, each tagged with the tactics it covers, with a maturity per node).
3. The chance the attack passes the whole chain is shown and falls as controls on more of its tactics improve; a node with a mature control on the first tactic scores a lower likelihood than the same node with none (a test pair proves it).
4. Where the rules give exactly one chain, Jev is not asked. Where the vector leaves more than one reading, the owner's `choices.csv` always wins if it names the CVE; otherwise the play asks Jev to choose from the listed chains, once per ambiguous CVE, and records the choice. A CVE with no threat row is not asked. Jev never writes a tactic or a sentence.
5. Tests use a judge double (ADR-0006): `make test` never calls Jev, and a test proves an ambiguous CVE reaches the judge with only the listed options and that a CVE with one reading does not reach it.
6. Failure: a vector with no rule row is ambiguous, and Jev is asked from the listed chains. A missing Jev key or replay capture refuses the run before it starts (as for any play with a Jev beat; a replay with no capture for a pass says "do a live run first"), and a Jev read that fails fails the run. Nothing is guessed or marked.
7. `notes.txt` names each CVE whose chain Jev placed, with the options offered and the one chosen, and the run summary counts them, so the owner can see which rows rest on a Jev choice and overrule one in `choices.csv`.
8. A node with no controls entry at all is scored as maturity 0 on every tactic; `notes.txt` names those nodes (not the report).
9. Failure: a controls row with a maturity outside 0 to 1, or a mitigation not in `mitigations.csv`, is refused before the run starts, with every other input error (the declared `maturity` 0 to 1 and `mitigations` reference checks), listing each (file, line, field).

---

## UND-128: Score each patch: risk removed minus patch cost
**Points:** 3 · **Owner:** Neo · **Needs:** UND-125, UND-127

**As the** farm owner,
**I want** each patch to carry the dollar risk it removes and the dollar cost to apply it,
**so that** the score is how much better off I am after the patch.

### Acceptance Criteria
1. Impact of a patch is the sum of the loss values of the workloads that run on its node (`workloads_exposed` names them). A node with no workloads has impact 0 and its patches score at most their cost (negative or zero).
2. `risk_removed` for a patch is, over its CVEs, likelihood (UND-127) times that impact, with the CVEs of one patch combined so the patch is not charged twice for the same workload loss (Morpheus fixes the combination rule; a test shows two CVEs on one package do not exceed the total impact).
3. `patch_cost` is downtime plus reboot: downtime is the owner's downtime cost per hour times the hours the patch takes, reduced for workloads that have replicas elsewhere; a reboot adds its cost only when the package needs one, meaning its source is in the owner-editable reboot list (see Assumptions). A test pair shows the same patch cost less when the workload has a replica.
4. `score` is `risk_removed` minus `patch_cost`; a patch with a high-impact, well-defended node can score negative and still appears.
5. A workload that appears on a node but has no loss value is named in `notes.txt` and counted at a default loss (a prop), never at zero silently; a node with no `costs.csv` row and no `default` row is likewise named and costed at zero downtime and reboot, so the owner sees the gap. `notes.txt` also names a node in the controls, workloads or costs files that is not in the package export, a node with no workloads, and a node with no controls.
6. Failure: a loss, cost or replica value that is negative or not a number is refused before the run starts, with every other input error (the declared checks), listing each (file, line, field).
7. Each patch is costed alone (the known limit in the Assumptions); a test shows two patches on one node each carry a full reboot cost.

---

## UND-129: The ranked report, with a running total and break-even
**Points:** 3 · **Owner:** Neo · **Needs:** UND-128

**As the** farm owner,
**I want** every patch in one ranked list with a running total,
**so that** I can read down it, see where patching stops paying, and draw the line myself.

### Acceptance Criteria
1. The play writes `report.csv` (declared `format: csv`; one header line, one row per patch) and the same rows as a readable table in `report.txt` (declared `format: text`), the formats declared on the stage file and not inferred from the names, with these 16 fields in this order and no others: `rank, node, source, from, to, cves_fixed, worst_cve, epss, known_exploited, chain, workloads_exposed, risk_removed, patch_cost, score, cumulative_risk_removed, break_even`. `chain` and the list fields are plain strings (see Assumptions). Defaults and missing-input notes are never in these files; they are in `notes.txt`.
2. Rows are ordered by `score` from highest to lowest; `rank` is 1 for the highest. Equal scores break by node then source, so two runs on the same files give the same file byte for byte.
3. `worst_cve` is the CVE of the patch with the highest EPSS (known-exploited first on a tie); `epss` and `known_exploited` are that CVE's.
4. `cumulative_risk_removed` is the running sum of `risk_removed` down the ranked rows.
5. `break_even` is true on every row whose score is above zero and false on the rest, and the first false row is the line the owner reads from; a fixture with both signs proves the split.
6. There is no stopping rule: every patch is ranked, including the negative ones.
7. Failure: when no patch is due, the report has its header line only and the summary line reads `result: nothing to patch`, not an error.
8. Failure: a run that stops part-way writes no report file (a half report is never left to be mistaken for a whole one).
9. The run summary on screen is printed by a `say` action as `name: value` lines, before the `wrote` lines: `result` (patches ranked, or nothing to patch), worth patching (score above zero), total risk removed (the last cumulative value), chains placed by Jev (with a pointer to `notes.txt`), notes (count, with a pointer to `notes.txt`), oldest threat data (as-of date), and one `limit` line saying costs are per patch, as if each were applied alone. The lines are also kept in `summary.json` (text, counts and dates only).

---

## UND-130: CVEs with no fix are listed apart
**Points:** 1 · **Owner:** Neo · **Needs:** UND-125

**As the** farm owner,
**I want** a separate list of the CVEs the release cannot fix yet,
**so that** I know what risk I carry that no patch removes, without it distorting the ranking.

### Acceptance Criteria
1. The play writes `unpatchable.jsonl` with one row per (node, source package, CVE) that has no fixed version, carrying the CVE id, its EPSS and `known_exploited`, and the workloads on that node. Rows are sorted known-exploited first, then EPSS high to low, then node, then source, so the same files give the same file every run.
2. No unpatchable CVE appears in the ranked report, in any `cves_fixed`, or in the running total.
3. A package with both a fixable and an unfixable CVE appears in both files: the fixable one in a patch, the unfixable one in the list.
4. Failure: none to handle; an empty list writes an empty file.

---

## UND-131: The play, its fixtures, and the docs
**Points:** 2 · **Owner:** Neo, Oracle · **Needs:** UND-125 through UND-130 (the play grows phase by phase and is finished here)

**As the** farm owner,
**I want** one play I can run on my own files, with a worked example and a guide,
**so that** I can use it without reading its code.

### Acceptance Criteria
1. `examples/farm/farm.yaml` (and any child plays it calls) passes `understudy check` and runs offline from the fixtures, producing `report.csv`, `report.txt`, `notes.txt` and `unpatchable.jsonl`. Offline means the committed sample capture: `--replay=examples/farm/sample/replay`. Tests use a judge double.
2. The fixtures and starter files (the input-files table) are small and invented: at least two nodes, one workload with a replica, one without, one KEV CVE, one CVE with no fix, one ambiguous vector, one patch that scores below zero, one defaulted input (to prove `notes.txt`). No real hostname, account or address appears in any tracked file.
3. A short end-to-end test runs the play on the fixtures and checks the whole report row by row against a hand-computed file.
4. The play's props (`kev_floor`, `unknown_epss`, `window_days`, `default_loss`, `hours_per_patch`, `reboot_cost`, `stale_days`) have defaults and are documented; the stage declares every input file's columns, which is the list of what each row must contain.
5. `docs/PLAYS.md` or a farm guide in `docs/` explains the model in the owner's words (assets, attack surface, chain, controls, patch cost, break-even), how to read the report and `notes.txt`, the maturity anchors, `today`, the replay command, the file formats, both known limits (costs are per patch; the running total counts a node's workloads once per patch, so two patches on one node slightly overstate risk removed), and how to produce the input files with `collect.sh`, `advisories.py` and `threats.py` (or says the script is pending if UND-126b slipped).
6. `docs/DOMAIN.md` (glossary) gains the words this play introduces (patch, chain, control, break-even, unpatchable, owner's chain choice) and `docs/CHANGELOG.md` notes the new play.
7. ShellCheck and the project's lint and test gates pass (`bobp make lint`, `bobp make test`), and the suite adds no live Jev or network call.

---

## Slices and order (for Morpheus to plan in small phases)

Six phases (detail in `ARCH_SPRINT34.md` section 10). Total 31 points: story 19 (UND-125 3, 126 1, 126b 2, 127 4, 128 3, 129 3, 130 1, 131 2), platform 12 (`map.sql` and `map.debian_rank` 3, `format:` 2, declared `columns:` validation 5, `say` 2).

| Phase | Work | Needs | Leaves runnable |
|---|---|---|---|
| 1. Patches | map.sql/debian_rank, declared validation, UND-125 | platform first | the play lists patches; bad host rows are refused with a list |
| 2. Threat data and unpatchable | UND-126, UND-130 | 1 | patches carry EPSS, KEV, vector; `unpatchable.jsonl` |
| 3. Chain and controls | UND-127 | 1, 2 | likelihood per CVE; Jev placement with a double |
| 4. Scoring | UND-128 | 1, 3 | `risk_removed`, `patch_cost`, `score` |
| 5. The report | `format:`, `say`, UND-129 | 4 | `report.csv`, `report.txt`, `notes.txt`, the summary |
| 6. Fetch script and finish | UND-126b, UND-131 | all; 126b may slip | fixtures, sample replay, end-to-end test, guide |

Phases 1 and 2 are first. Each phase leaves a runnable play.

## Out of Scope

- **How node, workload and control data is gathered from k3s** (kubectl, the API, an MCP source). The play reads files; the owner writes them or a later sprint gathers them.
- **Any MCP source kind** (decision 2: its own sprint, `docs/BACKLOG.md`).
- **Applying patches**, scheduling them, or rebooting anything. The play recommends and changes nothing.
- **Calibrated ranges, Monte Carlo or confidence intervals** (decision 9).
- **A stopping rule or budget** (decision 15): every patch is ranked; the owner chooses the line.
- **Debian urgency** as an input (decision 13).
- **Vulnerability scanning of container images or application dependencies**; only Debian source packages on the Pis.
- **Real data in the repo**: no real host names, addresses, accounts or workload values in any tracked file.
- **Platform changes beyond the four approved** (decisions 16-20): `map.sql` and `map.debian_rank`, `format:` on written files, declared `columns:` validation, and the `say` action kind. Anything else the play needs is raised as a separate decision.
- **A run that tolerates a missing Jev key** (decision 20): no marked rows, no list of unanswered CVEs.

## Open Questions

None. Decisions 1-20 close the design. The assumptions above are mine, not the owner's, and are cheap to reverse (numbers on 0-1 for maturity, plain numbers for dollars, the reboot list, the threat fetch script in the last phase).
