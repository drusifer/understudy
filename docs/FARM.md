# The farm play: which patches do you owe?

`examples/farm/farm.yaml` ranks the security patches a small farm of Debian machines is due. For each node it finds the packages that are behind a fix, works out the dollar risk each patch removes and what it costs to apply, and lists every patch best first with the point where patching stops paying. It is a play like any other (`docs/PLAYS.md` is the reference for the format); this page is what is particular to the farm. Every value below is invented.

TLDR:
    Three scripts make three input files, you write four small ones, and one command ranks the patches.
    A patch is one source package on one node, raised to the highest fixed version among the CVEs it fixes there.
    Score = risk removed minus patch cost. A score above zero is worth doing; the line is the break-even.
    Read `report.csv` (or `report.txt`) for the ranking, `notes.txt` for every default the run had to apply.
    `bobp make run ARGS="run examples/farm/farm.yaml --with today=2026-12-27 --replay=examples/farm/sample/replay"` runs the whole thing offline on the shipped sample.
    Commands below say `understudy run ...`; in this repo that is `bin/understudy run ...` (or `bobp make run ARGS="run ..."`, as in `docs/USER_GUIDE.md`), since `understudy` is not on your PATH.

## The model, in words

* **Assets and attack surface.** A node's assets are its workloads: what runs on it and what it would cost you to lose each (`workloads.csv`). Its attack surface is the installed packages (`hosts.jsonl`) that a known CVE (`advisories.jsonl`) names. The node's **impact** is the sum of its workloads' losses.
* **Patch.** One source package on one node, upgraded from the installed version to the highest fixed version among the CVEs it fixes there. Several binary packages of one source are one patch. A package at or above every fix is no patch.
* **Threat.** How likely a CVE is to be used against you in the window you count over (`window_days`, default 30). It starts from the CVE's **EPSS** (Exploit Prediction Scoring System: a public 0 to 1 estimate of how likely the flaw is to be exploited in the next 30 days). It is the larger of the CVE's EPSS and `kev_floor` when CISA lists it as known exploited (EPSS alone otherwise); a CVE with no EPSS is scored at `unknown_epss`. A window other than 30 days rescales the chance.
* **Chain.** The ordered steps (called tactics in MITRE **ATT&CK**, a public catalog of how attackers break into and move through machines) an attacker would pass through using the CVE, for example `initial-access > execution > privilege-escalation`. The chain is placed, in this order, by (1) your own choice in `choices.csv`; (2) `chain_rules.csv`, which matches the four CVSS words of the CVE's vector (attack vector, complexity, privileges, interaction; `*` matches any) and uses the rules with the most exact fields, when they read one chain; (3) Jev, when the rules read none or several, who picks among the listed chains and writes none of his own (he is shown the CVE id, its vector and its public summary, never a node, workload or control). Every chain Jev places is named in `notes.txt` so you can keep it in `choices.csv`; this includes a CVE that is in no patch (for example an unpatchable one), so a note can name a CVE you do not see in the ranking. A CVE with no vector has no chain and is not slowed by any control.
* **Controls and maturity.** A control is a mitigation you have on a node (`controls.csv`), and `mitigations.csv` says which tactics each covers. Its **maturity** is how well it is there, 0 to 1:

  | maturity | meaning |
  |---|---|
  | 0 | the control is not there |
  | 0.25 | it exists but is partial or unmonitored |
  | 0.5 | in place on most of the node, known to have gaps |
  | 0.75 | in place everywhere and checked now and then |
  | 1.0 | in place everywhere, checked, and tested against attack |

  For each tactic the node's best maturity counts (a tactic with no control is 0). The chance a CVE gets past the node is the product of (1 minus that strength) over the tactics of its chain, and the chance it lands is its threat times that. A node with no controls listed is scored at maturity 0 everywhere, and `notes.txt` says so.
* **Risk removed.** The chance that at least one CVE the patch fixes lands on the node, times the node's impact. Impact is counted once for the patch, so the risk removed never passes it.
* **Patch cost.** Downtime per hour times hours the patch takes, scaled by how much of the node's workloads the downtime takes down (a workload with replicas loses less: its share counts as 1 divided by 1 plus its replicas), plus the reboot cost when the source package is listed in `reboot_packages.csv`. The node's own row in `costs.csv` is used, else the row named `default`, else the props `hours_per_patch` and `reboot_cost`.
* **Break-even.** The patches are ordered by score, highest first. A patch is worth doing while its score is above zero; the summary line `worth patching (score above zero): 2 (ranks 1 to 2)` says how many, and they are always the first ranks. A patch below the line still appears, with a negative score.
* **Unpatchable.** A CVE the release has no fix for yet. It is in no patch and no total; it is listed in `unpatchable.jsonl` with the nodes that have the package, known exploited first, then EPSS high to low, with the workloads on each node, so you can decide what to do by hand (isolate, mitigate, accept).

## Making the inputs

| file | made by | one row per |
|---|---|---|
| `hosts.jsonl` | `examples/farm/collect.sh` | installed package on each node |
| `advisories.jsonl` | `examples/farm/advisories.py` | CVE and source package |
| `threats.jsonl` | `examples/farm/threats.py` | CVE |

```sh
printf 'pi-a\npi-b\n' > nodes.txt                  # one ssh destination per line
examples/farm/collect.sh nodes.txt > hosts.jsonl    # read-only, your own ssh keys; exits 1 if a node cannot be reached
examples/farm/advisories.py trixie hosts.jsonl > advisories.jsonl     # Debian security tracker, for the packages found
examples/farm/threats.py advisories.jsonl > threats.jsonl   # EPSS, CISA known-exploited list, NVD CVSS vector
```

`advisories.py <release> <hosts.jsonl>` takes the release by codename and keeps only advisories for source packages found in the host file; `--tracker FILE` reads a tracker JSON you saved instead of downloading it. The tracker's own `urgency` is never read. `threats.py` sends the CVE ids (never a node name or workload) to EPSS (api.first.org), CISA and the NVD, writes nothing until every source has been read, and exits 1, naming the source, when one cannot be. The NVD is throttled to 5 requests per 30 seconds, or 50 with `NVD_API_KEY` in the environment (sent only as a request header). Each script's header says more.

You write four files; the shipped `sample/` shows each:

* `workloads.csv`: `workload,node,loss,replicas` (all four columns must be in the header, even when you leave `loss` or `replicas` blank; blank values are fine and are noted)
* `controls.csv`: `node,mitigation,maturity`
* `costs.csv`: `node,downtime_per_hour,patch_hours,reboot_cost` (a row named `default` serves any node without its own)
* `choices.csv` (optional): `cve,chain`, your own chain for a CVE; it always wins

`mitigations.csv`, `chain_rules.csv` and `reboot_packages.csv` ship as starting points to edit.

## File formats and declared columns

The run checks every declared column of every file before anything runs and prints every problem together (`docs/PLAYS.md`, "Declared columns").

| file | declared columns |
|---|---|
| `hosts.jsonl` | `host`, `package`, `source`, `version`: all required |
| `advisories.jsonl` | `cve`, `source` required; `status` required, `open` or `resolved`; `fixed` (blank while open); `summary` |
| `threats.jsonl` | `cve` required and unique; `epss` number 0 to 1; `known_exploited` true or false; `cvss_vector` (its shape is checked, v3.0, v3.1 or v4.0; blank is let through); `as_of` date |
| `workloads.csv` | `workload`, `node` required; `loss` number at least 0 (blank is `default_loss`, with a note); `replicas` whole number at least 0 (blank is 0, with a note) |
| `controls.csv` | `node` required; `mitigation` required and listed in `mitigations.csv`; `maturity` required, 0 to 1 |
| `costs.csv` | `node` required and unique; `downtime_per_hour`, `patch_hours`, `reboot_cost` required, numbers at least 0 |
| `reboot_packages.csv` | `source` required |
| `mitigations.csv` | `mitigation`, `tactic` required (one row per tactic); `name` |
| `chain_rules.csv` | `attack_vector` (`network`, `adjacent`, `local`, `physical`, `*`), `complexity` (`low`, `high`, `*`), `privileges` (`none`, `low`, `high`, `*`), `interaction` (`none`, `required`, `*`), `chain` (tactics joined by ` > `); all required |
| `choices.csv` | `cve` required and unique; `chain` required and listed in `chain_rules.csv` |

Tactic names are ATT&CK enterprise short names in kebab case (`initial-access`, `execution`, `privilege-escalation`).

## Props

Give one with `--with name=value`; a file prop takes a path (`--with workloads=my/workloads.csv`).

| prop | default | what it is |
|---|---|---|
| `hosts`, `advisories`, `threats`, `workloads`, `costs`, `controls`, `choices` | the shipped `sample/` files (`choices` has none) | the input files above; `reboot_packages`, `mitigations` and `chain_rules` can be given the same way |
| `kev_floor` | 0.5 | least threat chance of a known-exploited CVE |
| `unknown_epss` | 0.0001 | threat chance of a CVE with no EPSS |
| `window_days` | 30 | days the risk is counted over |
| `stale_days` | 7 | days before the threat file is called stale (a note) |
| `default_loss` | 1000 | dollar loss of a workload with no loss |
| `hours_per_patch` | 0.5 | hours a patch takes on a node with no costs row |
| `reboot_cost` | 0 | dollar cost of a reboot on a node with no costs row |
| `today` | today's date | `YYYY-MM-DD`; the date the threat file's age is measured against. Give it for a repeatable run (a replay of the sample) |

## Running it

```sh
bin/understudy run examples/farm/farm.yaml \
  --with hosts=hosts.jsonl --with advisories=advisories.jsonl --with threats=threats.jsonl \
  --with workloads=workloads.csv --with controls=controls.csv --with costs=costs.csv
```

A live run asks Jev (and needs the TypeSafe key) only for a CVE whose chain neither your choices nor the rules settle. With none, it never calls him. The files are written to the run folder (`.understudy/runs/run-<stamp>-<id>/`, or `--out`), and a summary is printed.

**The offline replay** runs the shipped sample with Jev's one captured answer and no key, no network:

```sh
bin/understudy run examples/farm/farm.yaml --with today=2026-12-27 --replay=examples/farm/sample/replay
```

It ranks 3 patches, 2 worth doing. `today=2026-12-27` keeps the sample's threat data (read 2026-12-26) from being called stale.

## Reading the output

**`report.csv`** (for a spreadsheet) and **`report.txt`** (the same rows as a table) hold one row per patch, ordered by score, highest first, then node, then source:

| column | meaning |
|---|---|
| `rank` | place in that order |
| `node`, `source`, `from`, `to` | the patch: package on node, installed version to highest fix |
| `cves_fixed` | the CVEs it fixes, sorted, joined with `; ` |
| `worst_cve` | the one with the highest EPSS (known exploited first on a tie, then lowest id); its threat and chain are the ones shown |
| `epss` | its EPSS, or `unknown (scored at 0.0001)` |
| `known_exploited` | in CISA's list or not |
| `chain` | the chain of the worst CVE, not of every CVE the patch fixes |
| `workloads_exposed` | every workload on the node, whichever CVE |
| `risk_removed`, `patch_cost`, `score` | dollars: risk removed, cost, and the difference |
| `cumulative_risk_removed` | the running total of `risk_removed` down the ranking |
| `break_even` | `true` while the score is above zero |

An invented row: `1,pi-a,openssl,3.5.4-1~deb13u1,3.5.5-1~deb13u2,CVE-2099-0001; CVE-2099-0002,CVE-2099-0002,0.31,true,execution > privilege-escalation,db; web,2008.00,43.75,1964.25,2008.00,true`.

**`notes.txt`** is every default the run applied and every input it found short, one line each (`about`, then the note): a CVE with no EPSS, a threat file older than `stale_days`, a node with no controls, no workloads or no costs row, a workload with no loss or replicas, a name in one file but not in the package export, and each chain Jev placed (with the options he had and how to keep the answer in `choices.csv`). Read it before you trust the ranking.

**`unpatchable.jsonl`** is described above. **The summary** printed at the end gives the result, how many patches are worth doing (`ranks 1 to N`), the total risk removed, CVEs with no fix yet, chains placed by Jev, notes, the age of the oldest threat data and the limit below. A run with nothing to patch is not an error: the files hold their headers only and the outcome is `nothing_to_patch`.

## Known limits

* **Costs are per patch.** Each patch is costed as if applied alone. Patches on one node share a reboot (and one downtime window), so a set of them costs less than the cost column adds up to.
* **The running total counts per patch.** `cumulative_risk_removed` adds each patch's risk removed, and each counts the node's workloads once. Two patches on one node therefore overstate the risk removed together (they share one chance of loss), so read the total as an upper bound where a node has several patches.
* **The `no choices` message appears on screen only.** When the optional `choices.csv` is absent, the run says so on the terminal; the message is not in `notes.txt`.
* **Names are written unescaped.** Node and package names go into `report.csv`, `report.txt` and `notes.txt` as they are. A name that starts with `=`, `+`, `-` or `@` could run as a formula if a spreadsheet opens `report.csv`. The data is yours (owner-supplied), so the play does not guard it; do not open a file from a source you do not trust in a spreadsheet.
* **The sample replay can go stale.** `examples/farm/sample/replay` is one live Jev answer to the sample's one ambiguous CVE. If the sample's ambiguous CVE list or the `choose_chain` question changes, the capture no longer matches and the replay stops; it needs a fresh live read (a run without `--replay`, with the key).
