# Architecture Document: Sprint 34, the farm vulnerability play

*   **Status**: Revised 2026-12-27 for owner decisions 16 to 20; awaiting Smith Gate 2 (and Cypher's story edits, section 12)
*   **Author**: Morpheus
*   **Last Updated**: 2026-12-27
*   **Scope**: Sprint 34 Architecture (stories `STORY_SPRINT34.md`, UND-125 to UND-131; owner decisions 1-20 in `OWNER_DECISIONS_FARM_PLAY.md`, closed and not reopened)

---

## 1. Executive Summary & System Overview

The farm play turns six owner files, three script outputs and two shipped tables into a ranked list of patches (one source package on one node), each scored in relative dollars as risk removed minus patch cost, with a running total and the break-even row marked, plus a separate list of CVEs that have no fix.

**The design in one paragraph.** The model is arithmetic over joined rows. The platform has no action that multiplies, takes a product, ranks or sums running totals, cannot order Debian versions, cannot write CSV or text, cannot check an input file's contents, and has no way to print a summary. The owner approved four general additions (decisions 16 to 20): **FW-1** `map.sql` and `map.debian_rank`; **FW-2** an explicit `format:` on written files; **FW-3** declared validation on stage files with `columns:`; **FW-4** a `say` action kind. The formulas live in `farm.yaml` as SQL the owner can read and edit. Nothing in `src/play` knows about CVEs, nodes or patches.

**Key drivers:** formulas visible and editable (data and SQL in YAML, no hidden constants); every defaulted or missing input is named in `notes.txt`, never silently zero; every bad input row is reported at once, before the run starts; the same files and Jev answers give the same bytes (DOMAIN invariant 10); Jev only chooses among listed chains (ADR-0013); no real host, account or address in any tracked file.

**Non-goals:** gathering node, workload or control data from k3s; an MCP source; applying patches; ranges or Monte Carlo (decision 9); a stopping rule (decision 15); Debian urgency (decision 13); running without a Jev key or capture (decision 20).

## 2. System Context & Boundaries

```mermaid
graph LR
    Pis["Raspberry Pis (ssh)"] -->|"collect.sh, read-only"| Hosts["hosts.jsonl"]
    Tracker["Debian security tracker"] -->|"advisories.py"| Adv["advisories.jsonl"]
    Public["EPSS, CISA KEV, NVD (public network)"] -->|"threats.py"| Thr["threats.jsonl"]
    Owner["Owner CSVs: workloads, controls, costs, choices; starters: mitigations, chain_rules"] --> Play
    Hosts --> Play["farm.yaml (understudy run)"]
    Adv --> Play
    Thr --> Play
    Play -->|"public CVE facts only"| Jev["Jev (choose a chain)"]
    Play --> Run["run folder: report.csv, report.txt, notes.txt, unpatchable.jsonl"]
```

* **Trust domains:** owner files are trusted; the three script outputs are untrusted *data* (network, ssh) and are validated by the same declared checks as owner files before any beat runs; Jev's answers are constrained to listed chains.
* **What leaves the machine:** `threats.py` sends CVE ids to public services (this reveals roughly which Debian source packages the farm runs; accepted; no hostnames or workloads). Jev receives, per ambiguous CVE, only the CVE id, its CVSS vector, its public advisory summary and the listed chains. No host, workload, loss or control value reaches Jev (Switch to confirm at the threat pass).
* **The play touches no network itself;** the only outbound call is the Jev read. It changes nothing on any Pi.
* **Process model:** unchanged.

## 3. Component & Container Architecture

### Platform additions (approved, decisions 16 to 20)

| Id | Component | Responsibility | Inputs | Outputs |
|---|---|---|---|---|
| FW-1 | `map.sql` (`src/play/stages_sql.py`), SQL helper in `src/play/sql.py` | Run one owner-written `SELECT` over named pieces in the run's DuckDB, file access locked | `from: [pieces]`, `sql:`, `columns:` only for a piece with no declaration (computed or possibly empty) | rows, every SELECT column kept (nulls too), in the SELECT's order |
| FW-1 | `map.debian_rank` (same module; python-debian `Version`) | Order version texts by Debian rules (epoch, tilde) and rank them | `from`, `field`, `into`, optional `by` | each row plus `into`: rank of its `field` among the distinct values (per `by` group), 1 lowest, equal versions share a rank |
| FW-2 | Written-file formats (`src/play/tables.py`, `run.py`, `check.py`, schema) | A written stage file declares `format: csv`, `text` or `jsonl`; no `format` is `jsonl` as today. Never inferred from the name | rows, the file's `columns` (ordered names) | `csv` with a header row; `text` an aligned plain table of the same columns |
| FW-3 | Declared validation (`src/play/validate.py`, `loader.py`, `check.py`, `cli.py`, schema) | Read a stage file's `columns:` declaration; convert and check every row; collect all problems | the file and its declaration | typed rows, or the list of problems (file, line, field, why) |
| FW-4 | `say` action kind (`vocabulary.py`, `loader.py`, `check.py`, `plan.py`, `run.py`, `cli.py`, schema) | `do: { say: <piece> }` prints each field of a one-row piece as a line at the end of the run | a one-row piece | lines before the `wrote` lines |

DuckDB 1.5.6 refuses any Python function unless numpy is installed, so the Debian comparison is a plain Python action producing an integer column, and SQL compares integers.

### The farm play (inside the story)

| Component | Responsibility | Inputs | Outputs |
|---|---|---|---|
| `examples/farm/farm.yaml` | The play: stage (props, files with declared columns), the formulas as `map.sql` beats, four writers, one `say` | the files below | `report.csv`, `report.txt`, `notes.txt`, `unpatchable.jsonl` |
| `examples/farm/choose_chain.yaml` | Called once per ambiguous CVE: Jev chooses one listed chain | `candidates`, `facts`, the row's `cve` | the chosen chain (one row) |
| `examples/farm/mitigations.csv`, `chain_rules.csv` | Starter data, owner-editable | n/a | read by `farm.yaml` |
| `examples/farm/sample/` | Invented fixtures, plus `sample/replay/` (a committed capture of one pass) so the shipped run needs no key | n/a | n/a |
| `examples/farm/threats.py` | Fetch public threat data for the CVEs in an advisories file (UND-126 AC7) | `advisories.jsonl` | `threats.jsonl` |
| `examples/farm/advisories.py` | Stops emitting `urgency` (UND-125 AC8) | tracker JSON | `advisories.jsonl` |

### Declared validation: the `columns:` contract (FW-3)

On a **file the play reads**, `columns:` is a mapping from field name to a spec. A file with no `columns:` reads exactly as today; existing plays are unaffected.

| Key | Meaning |
|---|---|
| `type` | `text` (default), `number`, `integer`, `boolean` (`true`/`false`), `date` (`YYYY-MM-DD`). CSV cells and JSON values are converted to it; a blank cell becomes null |
| `required` | a blank or missing value is a problem (default false) |
| `unique` | no two rows share the value |
| `min`, `max` | inclusive limits for `number` and `integer` |
| `in` | `<file>.<column>`: the value must appear in that column of another file the play reads (checked after both are read) |
| `values` | an inline list the value must be one of |
| `default` | the value used when blank (typed like the column). **The farm play uses it only where the story asks for no note**; where a default must be named in `notes.txt`, the SQL applies it so the note can be written |

`values` is a small addition to the owner's list, needed for `status` (open or resolved). **`pattern` was built and removed (Phase 1 UAT, owner ruling):** a regular expression on untrusted file values can run without end (`(a+)+$` on 70 `a`s and a `!`), and a length cap or timeout does not fix that. The CVSS vector shape (UND-126 AC5) is therefore checked in a `map.sql` beat, where DuckDB's regular-expression engine (RE2) runs in time linear in the value; a vector that fails is refused from that beat, not from a declared column. A play that writes `pattern:` is refused by `check` as an unknown key.

* **When:** at the start of `understudy run`, after `check` and before the capture, the run folder or any beat. A problem is a refusal (exit 2, ADR-0005): the command prints one `understudy:` line per problem and writes nothing. The file's position is its real line number (a CSV's header is line 1).
* **Collected:** every file is read and every row checked; all problems from all files are printed together, in file then line order, a missing column once per file. A message names the file as written (`hosts.jsonl`, never the stage name or its folder). **At most 20 problems are printed**, then one line `and N more`.
* **Suggestions are bounded** (SEC-013): an `in:` message adds "did you mean" for only the first 20 bad values, compared against the first 1000 valid values in file order, so a huge file costs the same as a small one; a list of allowed values shows the first five and `and N more`. A deeply nested JSONL line is one problem ("is nested too deeply"), not a crash (SEC-012).
* **Called plays:** a stage file bound by a call is not re-validated (the caller's rows already passed).
* **What it gives the play:** typed rows. `map.sql` takes a declared piece's table contract from it (names and types), so the play does not repeat it. A computed piece, or one that may be empty, declares `columns:` on the `map.sql` beat as a list of names (text) or a name-to-type mapping, using the same type words.
* **`check`:** refuses an unknown key, a bad type, `min` or `max` on a non-number, a `default` not valid for its type, and an `in:` that names no file or column of the play, each with the nearest valid name. The JSON Schema (`schema/play.schema.json`) gains the `columns` shape for read files.

On a **file the play writes**, `columns:` is the ordered list of field names (needed by `csv` and `text`, refused with `jsonl`), and `format:` is required to be one of `csv`, `text`, `jsonl`.

### The input files

| File | Kind | Declared columns (the contract; the guide lists the same) |
|---|---|---|
| `hosts` | JSONL | `host` text required; `package` text required; `source` text required; `version` text required |
| `advisories` | JSONL | `cve` required; `source` required; `status` values `open`, `resolved`; `fixed` text (null while open); `summary` text. `urgency` is never read |
| `threats` | JSONL | `cve` required unique; `epss` number 0 to 1; `known_exploited` boolean; `cvss_vector` text (its CVSS v3.0, v3.1, v4.0 shape with AV, AC, PR, UI is checked in a `map.sql` beat, not a declared pattern); `as_of` date |
| `workloads` | CSV | `workload` required; `node` required; `loss` number min 0 (blank allowed: default with a note); `replicas` integer min 0 (blank allowed: 0 with a note) |
| `controls` | CSV | `node` required; `mitigation` required, `in: mitigations.mitigation`; `maturity` number 0 to 1 required |
| `costs` | CSV | `node` required unique (a row named `default` applies to the rest); `downtime_per_hour`, `patch_hours`, `reboot_cost` numbers min 0 |
| `mitigations` | CSV, starter | `mitigation` required; `name`; `tactic` required |
| `chain_rules` | CSV, starter | `attack_vector`, `complexity`, `privileges`, `interaction` (a word or `*`), `chain` required (tactics joined by ` > `) |
| `reboot_packages` | CSV, starter | `source` required |
| `choices` | CSV, `optional: true` | `cve` required unique; `chain` required, `in: chain_rules.chain` (the owner places a CVE on a chain the table lists, so an owner's choice and Jev's are both chosen from the same list; to use a new chain, add a row to the table) |

Tactic names are ATT&CK enterprise tactic short names in kebab case (`initial-access`, `execution`, `privilege-escalation`, ...). The story's "tactic chain" column of `choices.csv` is named `chain`.

## 4. Runtime Interaction & Critical Flows

**The scene's flow** (flow beats only; every other beat is performed when first read):

```mermaid
graph TD
    C["report_writer: report.csv"] --> D["table_writer: report.txt"]
    D --> E["notes_writer: notes.txt"]
    E --> F["unpatchable_writer: unpatchable.jsonl"]
    F --> G["summarizer: do say totals"]
    G --> H{"due_checker: any patch?"}
    H -->|yes| I["done: outcome patches_ranked"]
    H -->|no| J["nothing_due: outcome nothing_to_patch"]
```

1. **Before the first beat:** `run` loads and `check`s the play, validates every declared file (all problems, all files, exit 2 on any), then picks the capture; no key and no replay capture is refused here as for any play with a Jev beat (decision 20).
2. **Write.** The first writer reads its piece, which makes the engine perform the data work in dependency order, including the `each` call that asks Jev once per ambiguous CVE (a failed Jev read fails the run, exit 1, as today). Four writers, one per file; all published only when the scene reaches a final beat (invariant 8).
3. **Say.** `summarizer` prints the summary lines; `due_checker` picks the final beat: an empty report is a normal finish with outcome `nothing_to_patch` (UND-129 AC7).

**Data flow, stage by stage** (each line is one or two `map.sql` beats; names are working names):

| Step | Piece | What it does |
|---|---|---|
| 1 | `versions`, `due` | `versions` lists every installed and fixed version of each source as `{source, version}`; `map.debian_rank` (`by: source`) ranks them; `due` joins distinct (node, source, installed version) to the resolved advisories of that source and keeps rows whose fixed rank is above the installed rank. `to` is the fixed version with the highest rank among a patch's due rows. |
| 2 | `unfixed` | Open advisories (`fixed` null) joined to the (node, source) pairs that have the package installed. Feeds `unpatchable`. |
| 3 | `threat_facts` | One row per CVE seen in steps 1 and 2: epss, known_exploited, vector, as_of, or the defaults when it has no threat row. |
| 4 | `vectors` | The four CVSS words (section 7). |
| 5 | `readings`, `candidates` | Match `chain_rules` (wildcards, most specific wins); one chain is placed, otherwise ambiguous with listed candidates. |
| 6 | `asked` | `each: ambiguous` calls `choose_chain.yaml`. |
| 7 | `chains` | One chain per CVE: `choices.csv`, else the single rule reading, else Jev's pick; a CVE with no threat row has none. |
| 8 | `strength` | Per node and tactic, the best maturity of any control covering the tactic (0 when none). |
| 9 | `likelihood` | Per node and CVE: threat frequency times the chance of passing every tactic. |
| 10 | `patch_risk` | Per patch: combine its CVEs, times the node's impact. |
| 11 | `patch_cost` | Per patch: downtime reduced by redundancy, plus reboot. |
| 12 | `report` | Round to cents, score, order, rank, running total, break-even, the 16 fields. |
| 13 | `unpatchable` | Order and shape the open CVEs. |
| 14 | `notes` | `map.concat` of one note piece per kind of default or gap. |
| 15 | `totals` | One row of labelled values for `say`. |

After Phase 1 the play already lists patches; each later phase adds a column group.

## 5. Interface & Contract Specifications

### `farm.yaml` stage

* **Files:** the ten above, each with `columns:`. The three script outputs and `workloads`, `controls`, `costs` have `path:` defaults under `sample/`; `mitigations` and `chain_rules` default to the starters beside the play; `choices` is `optional: true`. Outputs: `report_csv` (`format: csv`), `report_txt` (`format: text`), `notes_txt` (`format: text`), `unpatchable` (`format: jsonl`).
* **A key or a capture is needed to run** (decision 20), even when no CVE is ambiguous. The shipped sample runs offline with `--replay=examples/farm/sample/replay` (a committed capture of the one ambiguous CVE's pass); tests use a judge double through `main(make_jev=...)`.
* **Props:**

| Prop | Kind | Default | Meaning |
|---|---|---|---|
| `kev_floor` | range 0 to 1, step 0.05 | 0.5 | threat frequency is at least this when the CVE is in KEV |
| `unknown_epss` | range 0 to 0.01, step 0.0001 | 0.0001 | the lowest threat frequency, for a CVE with no threat row |
| `window_days` | count 1 to 365 | 30 | EPSS is a 30-day probability; a longer window raises it |
| `default_loss` | count | 1000 | loss for a workload with no value |
| `hours_per_patch` | range 0 to 24, step 0.25 | 0.5 | for a node with no costs row and no `default` row |
| `reboot_cost` | count | 0 | likewise |
| `stale_days` | count 1 to 365 | 7 | a threat file older than this gets a note |

* **`today`:** not a prop (there is no text kind); passed as `--with today=2026-12-27` for staleness. Left out, the calendar date is used. It is the only input to `notes.txt` that is not a file; the e2e test always passes it.
* **Reboot rule (decided at plan review, cheap to reverse):** a patch costs a reboot when its source is listed in `reboot_packages.csv`, an owner-editable table like the others (one column `source`, required; a starter beside the play lists `linux`, `raspi-firmware`, `systemd`, `glibc`). A CSV is validated by the same declared columns and is edited without touching SQL, which the earlier in-play `map.rows` list was not. It is a tenth stage file.
* **`format:` default (decided at plan review):** a written file with no `format:` is `jsonl`. That is the plain default of an optional key, not a shim for an old shape: JSONL is the engine's native row format, there is no second code path or flag, and nothing is deprecated. Requiring `format: jsonl` would mean editing every existing play and fixture (19 written files today) for no new behavior. A `format` that is present must be `csv`, `text` or `jsonl`.
* **`--with` handling (decided at plan review, no fifth addition):** an unknown `--with` name is already refused with the nearest name the play uses (`PLAYS.md`, "Props"); `today` is used by the SQL, so it is accepted. A malformed `today` is not checked by the CLI and gets no new check: the SQL casts it with `CAST('{{ today }}' AS DATE)`, so a bad value fails that beat with DuckDB's conversion error naming the value (exit 1, not 2). That satisfies Smith's nit (a refusal with a message) without a text or date prop kind.
* **The sample replay (decided at plan review):** recording `examples/farm/sample/replay` needs one live Jev read on the invented fixtures, with `choices` absent so the ambiguous CVE reaches Jev. SDLC section 5 allows live Jev runs only with the owner's go-ahead, so before S34-6.2 starts the owner supplies `TYPESAFE_API_KEY` in the environment of that one run and says go; about one request. The key is never written to a file or the log.

### Files written

`report.csv` and `report.txt` carry `rank, node, source, from, to, cves_fixed, worst_cve, epss, known_exploited, chain, workloads_exposed, risk_removed, patch_cost, score, cumulative_risk_removed, break_even`.

* `format: csv`: comma, `\n`, quotes where needed, null is an empty cell, booleans `true`/`false`, numbers as the SQL gave them (already rounded). `format: text`: the same columns padded to their widest cell, two spaces between, a header and a dashed rule, trailing spaces trimmed. No rows gives the header only (UND-129 AC7).
* `cves_fixed` and `workloads_exposed` are ids (names) sorted and joined with `; `. The count UND-125 AC4 mentions is the number of ids; it is not a seventeenth field.
* `notes.txt`: `format: text`, columns `about, note`, ordered by kind then subject. `unpatchable.jsonl`: `node, source, cve, epss, known_exploited, workloads` (an array), known-exploited first, EPSS high to low, node, source, cve.

### Run summary on screen (FW-4)

`do: { say: totals }` prints each field of the one-row piece as `<name>: <value>`, underscores shown as spaces, in field order, after the beat lines and before `wrote ...` and `outcome: ...`. The `totals` SELECT names its fields to read well:

```
result: 7 patches ranked              (or: result: nothing to patch)
worth patching (score above zero): 4
total risk removed: 1234.56
chains placed by Jev: 1 (see notes.txt)
notes: 5 (see notes.txt)
oldest threat data: 2026-12-20
limit: costs are per patch, as if each were applied alone; patches on one node share a reboot, so a set costs less than its sum
```

The lines are also kept in `summary.json` (text, counts and dates only).

### Failure messages (ADR-0005; no multi-line message, no new prefix)

Input problems are a refusal before the run starts, one existing-style `understudy:` line each, exit 2:

```
understudy: hosts line 4, source: missing
understudy: controls line 3, maturity: 1.5 is above the maximum 1
understudy: controls line 6, mitigation: M9999 is not a mitigation in mitigations
```

A missing key, or a missing replay capture, is the existing refusal (exit 2), and a Jev read that fails during the run fails the run (exit 1). The replay of an `each` pass with no capture today surfaces as a raw file error; it becomes a `JevError` naming the pass and saying "do a live run first" (a small fix inside the chain task, not a feature).

## 6. The risk model: formulas (decided here, owner may edit in `farm.yaml`)

Notation: node *n*, source package *s*, CVE *c*, patch *p = (n, s)* with CVE set *C(p)* (those with fixed version above the installed one).

1. **Threat frequency.** `base(c) = max(epss(c), kev_floor if known_exploited(c))`; no threat row gives `base = unknown_epss`. `freq(c) = 1 - (1 - base(c))^(window_days / 30)`; at 30 days it is `base`.
2. **Control strength.** `m(n, t)` is the highest `maturity` among `controls` rows of node *n* whose mitigation maps to tactic *t* in `mitigations`; 0 when none.
3. **Pass chance.** `pass(n, c) = product over tactics t in chain(c) of (1 - m(n, t))`. A CVE with no chain has `pass = 1`.
4. **Likelihood.** `L(n, c) = freq(c) * pass(n, c)`. A control of maturity 1 on any tactic makes the chain impossible.
5. **Combining CVEs on one patch without double counting.** `P(p) = 1 - product over c in C(p) of (1 - L(n, c))`, the chance at least one lands, treated as independent. Impact is counted once, so `risk_removed <= impact`.
6. **Impact.** `I(n) = sum of loss over the workload rows on n`, a blank loss at `default_loss`. `risk_removed(p) = round(P(p) * I(n), 2)`.
7. **Redundancy.** `share(w) = loss(w) / I(n)` (equal shares if `I(n)` is 0); `D(n) = sum over w of share(w) / (1 + replicas(w))`; a node with no workloads has `D(n) = 1`. Deliberately simple (decision 9).
8. **Patch cost.** `downtime(p) = downtime_per_hour(n) * patch_hours(n) * D(n)`; `reboot(p) = reboot_cost(n)` when `s` is in `reboot_packages`, else 0; `patch_cost(p) = round(downtime + reboot, 2)`. A node's cost row is its own, else `default`, else (`downtime_per_hour` 0, the `hours_per_patch` and `reboot_cost` props) with a note.
9. **Score and report.** `score = risk_removed - patch_cost`; ordered by `score` descending then node then source; `rank` from 1; `cumulative_risk_removed` the running sum of `risk_removed`; `break_even` is `score > 0`. `worst_cve` has the highest epss (known-exploited first on a tie, then lowest id); the row's `epss`, `known_exploited` and `chain` are that CVE's.

Rounding happens once, to cents, so the sums add up on the page and the end-to-end test can be checked by hand.

**Worked example (seed for the hand-computed test):** node `pi-a`, workloads `web` (loss 1000, 1 replica) and `db` (loss 3000, 0 replicas); costs 100 per hour, 0.5 hours, reboot 0. A CVE with epss 0.2, not KEV, chain `initial-access > execution`, maturity 0.5 on initial access and none on execution: `freq 0.2`, `pass 0.5`, `L 0.1`; `I 4000`, `risk_removed 400.00`; `D = 0.25 / 2 + 0.75 = 0.875`, `downtime 43.75`, `score 356.25`. A second CVE on the package with `L 0.06` gives `P = 1 - 0.9 * 0.94 = 0.154`, `risk_removed 616.00`; never above 4000.

**Two known limits for the guide:** per-patch costs overstate the cost of a set (patches on one node share a reboot); and `cumulative_risk_removed` is the plain running sum (UND-129 AC4), so two patches on one node, which can lose its workloads only once, slightly overstate the risk removed.

## 7. The chain: rules, ambiguity and Jev

**CVSS vector to words.** `AV` gives `network, adjacent, local, physical`; `AC` `low, high`; `PR` `none, low, high`; `UI` `none` or `required` (v3 `R`; v4 `P` and `A`). Read with DuckDB `regexp_extract` (RE2, linear time). There is no declared `pattern` (removed): a `map.sql` beat in the play checks each vector is v3.0, v3.1 or v4.0 with all four metrics, and a vector that fails fails the run (exit 1) naming the CVE and the value, rather than being collected with the file problems before start. UND-126 AC5 is met for `epss` by the declared 0 to 1 check and for the vector by that beat. No CVSS dependency.

**Rules (`chain_rules.csv`).** A row matches a CVE when each of its four fields equals the CVE's word or is `*`. Only the matches with the most non-`*` fields count.

| Distinct chains left | Meaning | What happens |
|---|---|---|
| 1 | one reading | placed by rule; Jev is not asked |
| 2 or more | ambiguous | candidates are those chains |
| 0 | no row for this vector | ambiguous; candidates are the table's chains that share the attack vector, else every chain in the table |

**Placement order, per CVE:** `choices.csv` (always; the owner overrules), else the single rule reading, else Jev. A CVE with no threat row has no vector: it gets no chain, `pass = 1`, and a note; it never reaches Jev (its frequency is the lowest anyway).

**Asking Jev (existing Jev beat and `each`).** `ambiguous` is rows `{cve}`; `asked` is `do: { play: choose_chain.yaml }`, `each: ambiguous`, with `candidates` and `facts` (`{cve, vector, summary}`) bound as the called play's stage files. `choose_chain.yaml`: `mine` (candidates of `{{ cve }}`), a Jev beat with `options: { from: mine, key: chain }` and that CVE's facts as `state`, `reduce.max` on probability, one written row. Every option is an owner-listed chain; Jev never writes a tactic or a sentence. Capture keys are per pass position, so a changed ambiguous list shows as a stale replay; `choices.csv` is the durable record, and `notes.txt` names each CVE Jev placed with the options offered and the one chosen, ready to copy (UND-127 AC7).

**Tests use a judge double (ADR-0006):** one test shows an ambiguous CVE reaches the double with exactly the listed chains and its answer is used; one shows a single-reading CVE and a CVE in `choices.csv` never reach it; one shows a failed read fails the run.

## 8. Cross-Cutting Concepts & Resilience

### Failure Modes & Error Handling

| Failure Mode | Trigger / Condition | System Behavior | User / Client Impact | Blast Radius |
|---|---|---|---|---|
| Bad input rows | any declared rule broken (missing, type, range, unique, unknown reference, unlisted value, malformed vector) | all files read, all problems printed, one `understudy:` line each; nothing started | exit 2 | none |
| No Jev key, or no replay capture | key unset and not replaying | refused before start, as any play with a Jev beat | exit 2 | none |
| A Jev read fails | network error, off-list answer twice (ADR-0004), missing capture of a pass in replay | the beat fails with its message; nothing published | exit 1 | the run |
| Missing but tolerable | CVE with no threat row; workload with no loss or replicas; node with no costs row, no `default`, no controls, no workloads; a node name in workloads, controls or costs that is not a host in hosts; stale threat file | a default is applied and a row is added to `notes.txt` naming it | the owner sees the gap | the rows concerned |
| Nothing to patch | no package is behind any fix | header-only report, `result: nothing to patch`, outcome `nothing_to_patch` | exit 0 | none |
| Advisory for a package no node has | normal | ignored silently (UND-125 AC7) | none | none |
| SQL mistake in the play | typo in a `map.sql` beat | the beat fails with DuckDB's message; `check` cannot see inside SQL, so each beat has a fragment test | exit 1 | the run |
| Partial run | any beat fails | nothing published | none left behind | none |

### Security & Privacy

* **Names are plain (SEC-011):** a piece or column name that `map.sql` writes into its SQL must match `^[A-Za-z_][A-Za-z0-9_]*$`. `check` refuses any other piece, declared column or `columns:` name, and the loader refuses it again at run time; the staged file has a counter name (`.stage-N.jsonl`), never the piece's, and its path is quote-escaped. Only the SELECT the owner wrote and props (numbers bound by their kinds) are otherwise pasted into SQL. Before this rule a crafted name could read a file before the lockdown.
* **`map.sql` file access is shut:** after the tables load the connection sets `enable_external_access = false` and locks its configuration, so a `SELECT` cannot read or write any file or fetch a URL (verified on DuckDB 1.5.6: reads and `COPY` are refused and the option cannot be switched back on). A test proves it. DOMAIN invariant 11 stays true for SQL.
* **Sensitive data:** hostnames, workloads and loss values stay in the owner's files and the git-ignored run folder. The repo is public: samples and guide use `pi-a`, `web`, `CVE-2099-0001`.
* **Validation is data-only:** no declared key runs a regular expression or any code on a value (`pattern` was removed for that reason); values enter SQL as table rows, only props are pasted into SQL (as numbers their kinds bound).
* **Network:** only `threats.py` and `advisories.py`, on public services, writing their files only on full success.

### Reproducibility

`map.sql` runs with `threads = 1` and every written piece has an `ORDER BY` ending in a unique key, so two runs on the same files and answers write byte-identical files. A test runs the play twice and compares the four files.

## 9. Decisions recorded and re-planned size

Owner decisions 16 to 20 answered the platform question: FW-1 yes, FW-2 yes with explicit `format:`, FW-3 replaced by declared stage-file validation, FW-4 replaced by a `say` action kind, and a missing Jev key stays an error. ADR-0068 to 0071 record them as Accepted.

| Item | Points | Why |
|---|---|---|
| FW-1 `map.sql`, `map.debian_rank`, python-debian dependency | 3 | new |
| FW-2 `format:` on written files (csv, text, jsonl) | 2 | new |
| FW-3 declared `columns:` validation: schema, loader, validator, `check`, cli, typed reads, `map.sql` contract | 5 | new; the largest platform piece |
| FW-4 `say` action kind | 2 | new |
| UND-125 patches | 3 | as story |
| UND-126a threat join, defaults, stale note | 1 | validation is declared, not written |
| UND-126b `threats.py` | 2 | EPSS (batched), KEV (one file), NVD (per CVE, throttled; optional `NVD_API_KEY`) |
| UND-127 chain and controls | 4 | story's 4; no Jev-stop machinery, plus CVSS words and wildcard match |
| UND-128 scoring | 3 | validation declared |
| UND-129 report | 3 | as story |
| UND-130 unpatchable | 1 | as story |
| UND-131 play, fixtures, docs | 2 | as story |
| **Total** | **31** | story 19, platform 12 |

## 10. Phases for Mouse (1 to 3 tasks each, in order)

| Phase | Tasks | Needs | Leaves runnable |
|---|---|---|---|
| 1. Patches | FW-1, FW-3, UND-125 | FW-1 and FW-3 first | the play lists patches to `patches.jsonl` (an interim sink, replaced in phase 5), refuses bad host rows with a list; `advisories.py` has no urgency |
| 2. Threat data and unpatchable | UND-126a, UND-130 | phase 1 | patches carry epss, KEV, vector; `unpatchable.jsonl` |
| 3. Chain and controls | UND-127 | phases 1 and 2 | likelihood per CVE; Jev placement with a double; missing-capture message |
| 4. Scoring | UND-128 | phases 1 and 3 | `risk_removed`, `patch_cost`, `score` (still JSONL) |
| 5. The report | FW-2, FW-4, UND-129 | phase 4 | `report.csv`, `report.txt`, `notes.txt`, the summary, nothing-to-patch outcome |
| 6. Fetch script and finish | UND-126b, UND-131 | all; 126b may slip, 131 then documents it as pending | fixtures, sample replay, e2e against a hand-computed file, guide, glossary, changelog |

**Test shape (ADR-0060).** Each formula beat and each validation rule is tested on a handful of invented rows (tilde and epoch, the mature-control pair, the replica pair, the two-CVE cap, the two-patches-one-reboot case, each default's note). Whole runs are kept to what only a whole run shows: the one end-to-end run checked row by row against a hand-computed file, one run refused with several problems from several files at once, and one with nothing to patch. No test calls Jev or the network; `threats.py` runs on saved responses.

## 11. Technical Stack & SDLC / Build Impact

* **Languages & Runtime:** Python 3.12.15; no change.
* **Core Libraries & Tools:** adds **python-debian** (`debian.debian_support.Version`, the Debian project's own implementation; GPL-2.0-or-later, compatible with this GPL-3.0 repo; pulls in `chardet`), per the owner's rule that generic utilities come from established packages. Not chosen: a hand-written comparison, `debian-inspector` (Apache-2.0; the fallback if the tree proves heavy), `apt_pkg` (a system package). DuckDB (pinned) supplies SQL, `regexp_extract`, `product`, windows and `string_agg`.
* **Build-Environment Check (CRITICAL):**
  * Does this design add a new language, package manager, runtime version, or external tool? **No.** One Python dependency through `docs/SDLC.md` section 4 (a Routine change): Neo edits `pyproject.toml`, runs `bobp make lock-py` and `bobp make install-py` in the FW-1 task, commits `pyproject.toml` and `uv.lock` together, and `bobp make security-scan` passes before the phase closes; an advisory is fixed or accepted by the owner with an expiry, never ignored. Neo reports the resolved tree and license to Switch. No Tank Phase 0.

## 12. Architectural Decisions, Debt, and the story deltas for Cypher

### Decision Records
* ADR-0071 (input validation is declared on the stage file; a `say` action kind; a missing Jev key stays an error), ADR-0070 (written files declare `format:`), ADR-0069 (Debian versions with python-debian), ADR-0068 (one general `map.sql`). All Accepted, owner decisions 16 to 20; in [DECISIONS.md](../DECISIONS.md).

### Acknowledged Technical Debt & Trade-offs
* **SQL in YAML is not checked by `understudy check`;** each beat has a fragment test. A later `check` could dry-run each query on empty tables.
* **A key (or capture) is needed even when no CVE is ambiguous** (decision 20), because the play has a Jev beat. Accepted by the owner.
* **Jev captures are keyed by pass position,** so a changed ambiguous list invalidates a replay; `choices.csv` is the durable record.
* **Two stated model limits** (section 6).
* **`today` is an undeclared `--with`** because the prop kinds have no text kind.
* **`values`** extends the owner's list of declared checks by one key (`pattern` was removed again; see section 3).

### Story deltas for Cypher (`STORY_SPRINT34.md`)

1. **Header, Goal, Assumptions.** Replace the "no Jev answer: the run STOPS and writes no report; the message lists every such CVE" assumption with: a run needs a Jev key or a replay capture to start, as any play with a Jev beat; a Jev read that fails fails the run; `choices.csv` is the owner's override. Replace the input-error wording ("collected, the run then stops once") with: input files are validated by checks declared on the stage file, before the run starts, all problems at once, exit 2, one `understudy:` line per problem naming file, line and field. Add the summary rule: printed by a `say` action as `name: value` lines. Say the owner's `choices.csv` column is `chain` and must name a chain listed in `chain_rules.csv`. Add: a CVE with no threat row has no chain, no control credit, and a note. Define the reboot rule (owner-editable list of source packages). Add `window_days`, `unknown_epss`, `stale_days` to the props; note `today` as a `--with`. Status line: no longer "awaiting Gate 1".
2. **Input files table.** Add the declared columns (types, required, ranges, references) from section 3; add `format` to the output files; keep the 16 field names.
3. **UND-125:** AC7 becomes "a package export line missing its source or version is refused before the run starts, with every other input error, listing each (file, line, field)". AC4: `cves_fixed` is the ids joined with `; `; "count" means the count of ids, not a field. Add the mechanism note: the Debian order comes from `map.debian_rank`.
4. **UND-126:** AC5 becomes the same refusal-before-start wording for an unreadable EPSS or malformed vector. AC4 unchanged. AC7 unchanged. Points: the play part is smaller (1), the script is its own task (2).
5. **UND-127:** AC4 keep, plus: the owner's `choices.csv` always wins, and a CVE with no threat row is not asked. AC5 keep (judge double). AC6 replace: a vector with no rule row is ambiguous; Jev is asked from the listed chains; a missing key or capture refuses the run before it starts, a failed read fails it, and nothing is guessed. AC7 keep. AC8 keep. AC9 becomes the declared `maturity` 0 to 1 and `in: mitigations.mitigation` checks, refused before start.
6. **UND-128:** AC3: say what "needs a reboot" means (the reboot list). AC5 keep, and add the node-name-not-in-hosts note and the no-workloads and no-controls notes. AC6 becomes the declared checks (loss, cost, replicas not negative, numeric), refused before start.
7. **UND-129:** AC1: `report.csv` is `format: csv` and `report.txt` is `format: text`, declared on the stage file, not inferred from the name. AC7: the summary line reads `result: nothing to patch`. AC8 stays (nothing published when a beat fails). AC9: the screen summary is the lines of section 5 printed by `say`, including `chains placed by Jev` and the known limit line.
8. **UND-130:** no change.
9. **UND-131:** AC1 add the offline command with the committed sample capture (`--replay=examples/farm/sample/replay`); AC4 the stage declares every file's columns, which is the "what each row must contain" list; AC5 the guide covers `today`, the replay command, the formats and both known limits; AC6 glossary adds `chain` owner choice words as planned.
10. **Out of Scope:** replace "Changes to the platform" with the four approved additions (decisions 16 to 20): `map.sql` and `map.debian_rank`, `format:` on written files, declared `columns:` validation, the `say` action kind. A missing-key-tolerant run is explicitly out.
11. **Slices and points:** add the four platform tasks and the new totals (story 19, platform 12, total 31) and the six phases of section 10.
