# Sprint 33 design: seams in `src/play/check.py` (UND-121)

Morpheus, 2026-12-25. Design only. Evidence: one-off probes on a copy of the coffee fixture (`Workspace.edit` then `check(load(...))`), scratchpad only.

## Finding: the premise mostly does not hold

Neo's Phase 3 tests already cover 116, 145, 153-154, 177, 182, 195, 219. Of the 14 line groups still missed, **12 are reached by a one-line edit to the coffee play**. The `Checker` needs no extraction for them; the rules are in methods but their inputs are plain YAML the fixture already carries.

| Missed lines | One-line edit (old -> new) | Message produced |
|---|---|---|
| 271 | `split_trade` `with:` drop `field: drinks,` | `map.split_by_share needs 'field'` |
| 274 | add `bogus: 1` to that `with:` | `map.split_by_share has no 'bogus'` |
| 282 | `segments: segments` -> `segments: segmentz` | `'segmentz' is not under data (did you mean 'segments'?)` |
| 284 | `field: drinks,` -> `field: 5,` | `5 must be a str` |
| 331-332 | the students node `if:`/`then:` -> `foo:`/`bar:` | `a decision node is ...` |
| 340-341 | students `drink: [...]` -> `drink: []` | `a leaf is a list of weighted rows` |
| 347-348 | drop `weight: 0.5` from one leaf row | `a row needs a weight ...` (plus the sum message) |
| 360-361 | leaf row key `temp` -> `tempp` | `'tempp' is not a declared outcome (did you mean 'temp'?)` |
| 374 | forbid `caffeine` -> `caffeinee` (or `drop: { or: [...] }`) | `'caffeinee' is not a declared outcome` |

Each is one little test in `CheckTests` using the existing `edit(...).problems()` + `assert_problem` pattern. No src change.

## The two lines that are not reachable that way

**311 (`on_empty` check): dead code. Extraction: NO. Deletion: YES.**
`schema/play.schema.json` `blendWith.on_empty` is an enum, and the schema runs on every beat `with:` (including `to:`-less beats read as pieces; a templated value renders before the schema). The loader refuses `on_empty: bogus` ("is not one of ['fail','fallback','skip']") before `check` ever sees it. Probed both ways. Delete `check.py` lines 309-311 and, since `ON_EMPTY` is used nowhere else, its import and `vocabulary.ON_EMPTY` (the schema owns the list; `blend.py` uses string literals). Less code, no reachable behavior change.

**289-290 (`calls itself`): reached, then the run crashes. Not a seam problem: a bug.**
`_Checker.subsketch` does add "play coffee_week.yaml calls itself" (confirmed by calling `_Checker(...).run()`), but `check()` then calls `loader.unused_variables`, which recurses through `children()` with no guard and ends in `RecursionError`. A user who writes a self-call gets a traceback, not the line. Smallest fix, in `loader.unused_variables` (not check.py): carry `seen: frozenset[Path]` and skip a child whose resolved path is in it. About 3 lines. The message text is unchanged; only the crash goes away. After it, one test through `check(load(...))` reaches 289-290. (Mutual recursion A->B->A has the same crash; same fix, same test shape optional.) This is a defect fix, not a refactor: record it as its own backlog/FIX item and give it its own commit.

## Extractions

| Candidate | Recommend |
|---|---|
| Module function `leaf_problems(rows) -> list[str]` / `segment_problems(segments)` taking plain data | **NO** - 340-348 and 145 are reached by one-line edits; a pure function would add a wrapper and move code for no new reach |
| Module function for `stage_with`/`param` | **NO** - 271-284 reached by one-line edits |
| `subsketch` / `_nearest` / `outward` | **NO** - already covered, or (289-290) blocked by the loader bug, not by a missing seam |
| Delete the `on_empty` check | **YES** |
| Guard `unused_variables` against self-calls | **YES** (separate bug commit) |

What stays as is: the whole `_Checker` class, `check()` signature, all message text. No seam extraction is justified by evidence; the "better seams" rule is not triggered here.

## Proof of no behavior change

- Tests only, plus deleting a branch the schema makes unreachable (proof: probe above; the loader error fires first).
- All existing check/stage tests pass unchanged; messages are byte-identical because no message string is edited.
- Run `bobp make test-q ARGS="-k sketch_check"` then the full `bobp make test`, then `bobp make test-coverage`: check.py missed should fall from 24-listed to 0, with 289-290 only after the loader fix.
- The deletion is verified by coverage (the lines vanish rather than stay missed) and by an unchanged `test_sketch_decide` `on_empty: skip` case.

## Order for Neo

1. Nine small tests from the table (one assertion each, no src change).
2. Delete lines 309-311, the `ON_EMPTY` import and constant; run the suite.
3. Loader self-call guard plus its test (own commit, referenced as a bug found).
