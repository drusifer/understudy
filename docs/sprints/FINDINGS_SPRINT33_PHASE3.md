# Sprint 33 Phase 3 findings (3.1, 3.2): src/play/check.py error branches

- Reduce without each: a beat read by others (no `to:`) with `reduce:` and no `each` gives "`reduce` folds the iterations of an `each`, and this beat has none" (lines 116, 231-232).
- `data.segments`: string share, bool share and missing share (one `subTest` each) give "every segment needs a name and a numeric share" (line 145).
- Unknown `initial:` (`wether`) gives "beat 'wether' is not in the scene's flow" with "did you mean 'weather'" (lines 153-154).
- A beat with both `to:` and `transitions:` is refused (177); `to:` an unknown beat names the path and the nearest beat (182); a final beat with `do:` is refused (195); a beat looping back with no path to a final beat is named (219).
- Unreachable lines: none; every line named in 3.1 and 3.2 was reached through `Workspace.edit` with no loader rejection, and no bug surfaced.
- check.py missed statements 68 -> 41 (78% -> 87%); eight new small tests in `CheckTests`, no src/ change.
