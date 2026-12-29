"""Every name a sketch may use, in one place: the checker validates against it, the stages register against it."""

OPERATORS = ("eq", "ne", "lt", "le", "gt", "ge", "in", "not_in", "has", "ends")
COMBINATORS = ("and", "or", "not")

NOTHING = "none"  # the outcome of a subsketch that found nothing: its caller gets no rows

# The kinds of stage a state's `do:` can name, each with the one field that names which (owner, 2026-10-30):
#   do: { map: { action: split_by_share } }    do: { sink: { name: ingredients } }
#   do: { reduce: { action: blend } }           do: { sketch: { file: seating } }
# A map turns rows into rows; a reduce turns many rows into fewer.
# A say prints the fields of a one-row piece:  do: { say: totals }  (the engine's `say: { name: totals }`).
STAGE_TYPES = {"map": "action", "reduce": "action", "sink": "name", "sketch": "file", "say": "name"}


def stage_of(state: dict) -> tuple[str, str] | None:
    """The (type, name) a state's `do:` names, or None when it has no `do:`."""
    do = state.get("do")
    if not do:
        return None
    ((kind, fields),) = do.items()
    return kind, fields[STAGE_TYPES[kind]]
