# Design: the per-row load in `each` (Sprint 33 finding)

Author: Morpheus. Status: for owner decision. Verdict: **no simple fix exists; recommend NOT proceeding to Neo.**

## The bug, measured

`_run_each` (`src/play/run.py`) calls `load(path, variables=values)` once per row. One load of
`categorize_merchant.yaml`, timed (20 loads, `perf_counter`): **36 ms** = YAML parse 27 ms, schema `_shape` 4 ms,
Jinja render 2 ms, the rest under 3 ms. Cost per run is therefore about 36 ms x rows.

In the 28 household tests (3.78 s) `_parse` ran 28 times for 1380 ms. The per-row loads are 7 of them, **214 ms (about
5% of the test time)**. The bigger parse cost is `household.yaml` itself: 5 parses, 830 ms, from `load_checked` and
`_declared_inputs`, nothing to do with `each`.

## Options weighed, against the plays that use `each`

| Child play | How it uses the row |
| :-- | :-- |
| `categorize_merchant.yaml` | whole values, one line (`{{ payee \| tojson }}`, `{{ (statements + descriptions) \| tojson }}`) |
| `link_refund.yaml` | `{% for label in options %}` builds the Jev options; `\| first \| default('')` |
| `review_score.yaml` | `eq: "{{ title }}"` inside a config string; `{{ mood \| default('fun') }}` inside prompt text |
| `seating.yaml` | `{{ showing \| default('19:30') }}` inside quoted config; `\| default(...)` on scalars |

* **(a) Parse once with placeholders, substitute per row, reject branching templates.** Fails on the evidence:
  three of four children loop, take defaults, or put a value inside a string. Rejecting them means rewriting the
  plays; substituting means writing a second template engine. More code, not less.
* **(b) Pass the row as run-time data (a one-row piece), load the child once per beat.** The right shape in the long
  run, and `_run_child` already binds pieces with `sources.provide`. But it is a language change, not a fix: row values
  that sit in *config* (`keep: { title: { eq: ... } }`, `match: { showing: ... }`) and the option loop in `link_refund`
  have no run-time form today. Every child play is rewritten and the Jev prompt text may shift, which breaks replay
  capture keys. Doing it for one child only leaves two paths, which the no-shims rule forbids.
* **(c) Cheaper parse.** PyYAML's C loader is in the venv but reads YAML 1.1 (`70:30` becomes a number; see
  `loader.py` header) and would be a direct dependency. `ruamel.yaml.clib` is ruled out. A cache of rendered text is
  ruled out, and an `lru_cache` of the lenient template already exists in `loader.py` (`_template`), which I would not
  extend.

## Decision

Make no change now. The per-row load is inherent while a play is a Jinja template: each row is a different program
text, so each row is parsed. The saving available without a cache, a dependency or a rewrite is zero. The cost is
36 ms a row against at least two Jev calls a row on a live run, and about 5% of the household test time.

If the owner wants it gone, it is a **Tier 1 epic: "the row is a piece"** (option b): rows reach a child as a bound
piece named `row`; config that needs a row value gets a reference form; `link_refund` gets an option-explode action;
all four children and `docs/PLAYS.md` ("Once per row") are rewritten outright (no back-compat); proof is the household
and evening replays byte-identical (outputs and `events.jsonl`) with Jev captures unchanged. Expected saving: about
27 + 4 + 2 = 33 ms per row. Do not start it for this saving alone.

## Small tests if it is ever done

* `_run_each` over N rows calls `load` once (count calls with a fake `load`; fake is fine, one real-run test beside it).
* A child that reads `row` gets that row's fields (one-row piece), two rows, two different answers.
* A config reference to a row field resolves per row; an unknown field is refused at `check`.
* Replay of household and evening: outputs and run-log identical to a stored baseline.

## Risks of leaving it

None new. If run time with a few thousand merchants matters, measure a real run first: 36 ms x rows is the whole cost.
