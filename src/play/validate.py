"""Declared validation of the files a play reads (ADR-0071).

A stage file that declares `columns:` is converted to its types and checked, every row of it, before the run starts:

    hosts: { kind: file, path: hosts.jsonl, columns: { host: { required: true }, cpu: { type: number, min: 0 } } }

`problems` reads every such file of a play (and the plays it calls) and returns one sentence per mistake, all together;
`typed_rows` is the same read for one file, which the run uses so a stage sees numbers and booleans, not text. A file that
declares no `columns:` is read as it always was.
"""

import math
import re
from datetime import date
from difflib import get_close_matches
from pathlib import Path

from src.play.inputs import PLAIN_NUMBER, PLAIN_WHOLE
from src.play.loader import bound_pieces, call_values, child_path, load
from src.play.model import Play
from src.play.sources.file import numbered_rows
from src.play.sql import TYPES
from src.play.vocabulary import stage_of

KEYS = ("type", "required", "unique", "min", "max", "in", "values", "default")
NEAREST_FOR = 20  # bad `in:` values that get a "did you mean" (a run prints no more problems than this)
NEAREST_FROM = 1000  # valid values compared for it: the first of them in order, so a huge file costs the same as a small one
SHOWN = 5  # values named in a message before "and N more"
CLIPPED = 40  # characters of a bad value a message shows
WORDS = {"text": "text", "number": "a number", "integer": "a whole number", "boolean": "true or false",
         "date": "a date written YYYY-MM-DD"}
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def nearest(word, choices) -> str:
    """` (did you mean 'x'?)` for the choice closest to `word`, or nothing."""
    match = get_close_matches(str(word), [str(choice) for choice in choices], n=1)
    return f" (did you mean {match[0]!r}?)" if match else ""


def listed(values) -> str:
    """The first few values, then `and N more`."""
    shown = [str(value) for value in values[:SHOWN]]
    return ", ".join(shown) + (f" and {len(values) - SHOWN} more" if len(values) > SHOWN else "")


def clipped(value) -> str:
    text = repr(value)
    return text if len(text) <= CLIPPED else text[:CLIPPED - 1] + "…"


def _number(value):
    if isinstance(value, str) and PLAIN_NUMBER.fullmatch(value.strip()):
        return int(value) if PLAIN_WHOLE.fullmatch(value.strip()) else float(value)
    if isinstance(value, int | float) and not isinstance(value, bool) and math.isfinite(value):
        return value
    raise ValueError


def _integer(value):
    if isinstance(value, str) and PLAIN_WHOLE.fullmatch(value.strip()):
        return int(value)
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    raise ValueError


def _boolean(value):
    if isinstance(value, bool):
        return value
    return {"true": True, "false": False}[value]


def _date(value):
    text = value.isoformat() if isinstance(value, date) else value
    if not isinstance(text, str) or not DATE.fullmatch(text):
        raise ValueError
    date.fromisoformat(text)
    return text


def _text(value):
    if not isinstance(value, str):
        raise ValueError
    return value


CONVERTERS = {"text": _text, "number": _number, "integer": _integer, "boolean": _boolean, "date": _date}


def convert(value, kind: str):
    """`value` as a `kind` (a CSV cell is text; a JSON value keeps its type); raises ValueError when it is not one."""
    try:
        return CONVERTERS[kind](value)
    except (ValueError, TypeError, KeyError) as error:
        raise ValueError(f"{clipped(value)} is not {WORDS[kind]}") from error


def _blank(value) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def declaration_problems(columns: dict, files: dict[str, dict]) -> list[tuple[str, str]]:
    """What is wrong with the `columns:` of one file, as (path inside `columns`, sentence). `files` is each file the play
    reads with its `columns:`, which an `in:` must name."""
    found = []
    for column, spec in columns.items():
        if not isinstance(spec, dict):
            found.append((column, "a column is a mapping of what it must be (type, required, ...)"))
            continue
        found += [(f"{column}.{key}", f"no such key{nearest(key, KEYS)}; the keys are {', '.join(KEYS)}")
                  for key in spec if key not in KEYS]
        found += [(f"{column}.{key}", problem) for key, problem in _spec_problems(spec, files) if key in spec]
    return found


def _spec_problems(spec: dict, files: dict[str, dict]):
    kind = spec.get("type", "text")
    if kind not in TYPES:
        yield "type", f"{kind!r} is not a column type{nearest(kind, TYPES)}; the types are {', '.join(TYPES)}"
        kind = "text"
    for key in ("required", "unique"):
        if key in spec and not isinstance(spec[key], bool):
            yield key, "is true or false"
    for key in ("min", "max"):
        if key in spec and (kind not in ("number", "integer") or isinstance(spec[key], bool)
                            or not isinstance(spec[key], int | float)):
            yield key, f"limits a number or integer column, and this one is {kind}" if kind not in ("number", "integer") \
                else "is a number"
    if "values" in spec and not (isinstance(spec["values"], list) and spec["values"]):
        yield "values", "is a list with at least one value"
    if "default" in spec:
        try:
            convert(spec["default"], kind)
        except ValueError as error:
            yield "default", f"does not suit the column: {error}"
    if "in" in spec:
        yield from _reference_problems(spec["in"], files)


def _reference_problems(reference, files: dict[str, dict]):
    file, _, column = reference.partition(".") if isinstance(reference, str) else ("", "", "")
    if file not in files:
        yield "in", f"{reference!r} is not <file>.<column> of a file the play reads{nearest(file, files)}"
    elif column not in (files[file] or {}):
        yield "in", f"{file!r} declares no column {column!r}{nearest(column, files[file] or {})}"


def _row(row: dict, columns: dict, line: int, seen: dict, found: list) -> dict:
    """The row with each declared column converted and checked; what is wrong is added to `found`."""
    typed = dict(row)
    for column, spec in columns.items():
        value = row.get(column)
        if _blank(value):
            value = spec.get("default")
            if _blank(value) and spec.get("required"):
                found.append((line, f"{column}: is required but {'blank' if column in row else 'missing'}"))
            typed[column] = None if _blank(value) else convert(value, spec.get("type", "text"))
            continue
        try:
            typed[column] = convert(value, spec.get("type", "text"))
            _limits(typed[column], spec)
            _unique(typed[column], column, spec, line, seen)
        except ValueError as error:
            found.append((line, f"{column}: {error}"))
    return typed


def _limits(value, spec: dict) -> None:
    """Raise ValueError saying how the converted `value` breaks the column's limits."""
    if "min" in spec and value < spec["min"]:
        raise ValueError(f"{value} is below the minimum {spec['min']}")
    if "max" in spec and value > spec["max"]:
        raise ValueError(f"{value} is above the maximum {spec['max']}")
    if "values" in spec and value not in [_same(allowed, value) for allowed in spec["values"]]:
        raise ValueError(f"{clipped(value)} is not one of {listed(spec['values'])}")


def _same(allowed, value):
    """An allowed value as the type of `value` (a date in YAML is a date object; the column holds its text)."""
    return allowed.isoformat() if isinstance(allowed, date) and isinstance(value, str) else allowed


def _unique(value, column: str, spec: dict, line: int, seen: dict) -> None:
    if not spec.get("unique"):
        return
    first = seen.setdefault(column, {}).setdefault(value, line)
    if first != line:
        raise ValueError(f"{clipped(value)} repeats line {first}")


def sentence(path: Path, line: int, text: str) -> str:
    """One problem as the command prints it: the file as it is on disk, the line (none for the file as a whole), the what."""
    return f"{Path(path).name}{f' line {line}' if line else ''}: {text}"


def read(path: Path, columns: dict) -> tuple[list[tuple[int, dict]], list[tuple[int, str]]]:
    """The typed rows of one file with their lines, and what is wrong in it as (line, sentence). A column the file lacks is
    one problem for the file (line 0): for a CSV header always, for a JSONL file when the column is required."""
    try:
        names, numbered, bad = numbered_rows(path)
    except ValueError as error:  # the file cannot be read as text at all
        return [], [(0, str(error).removeprefix(f"{path} "))]
    csv_file = Path(path).suffix == ".csv"
    absent = [column for column, spec in columns.items() if column not in names and (csv_file or (spec.get("required") and numbered))]
    found = [(0, f"column {column!r} is missing{nearest(column, names)}") for column in absent] + bad
    present = {column: spec for column, spec in columns.items() if column not in absent}
    seen: dict = {}
    rows = []
    for line, raw in numbered:
        rows.append((line, _row(raw, present, line, seen, found)))
    return rows, sorted(found, key=lambda each: each[0])


def typed_rows(path: Path, columns: dict) -> list[dict]:
    """The rows of a declared file as the run reads them; the run starts only after `problems` found none, so this raises
    only when the file changed in between."""
    rows, found = read(path, columns)
    if found:
        raise ValueError("\n".join(sentence(path, line, text) for line, text in found))
    return [row for _, row in rows]


def _reads(sketch: Play, bound: frozenset[str] = frozenset()):
    """Each (play, bound files) of this play and the plays it calls, a bound file being one a caller fills."""
    yield sketch, bound
    configs = [*sketch.machine["states"].values(), *(s.config for s in sketch.sources.values() if s.kind == "stage")]
    for config in configs:
        called = stage_of(config)
        if called and called[0] == "sketch" and child_path(sketch, called[1]).is_file():
            given = call_values(config)
            child = load(child_path(sketch, called[1]), variables=given, lenient="each" in config)
            yield from _reads(child, frozenset(bound_pieces(sketch, child, given)))


def problems(sketch: Play) -> list[str]:
    """Every problem in every declared file the play reads, in file then line order, one sentence each, each naming the
    file as it is on disk. A file a call binds is not read, and a file read twice (a play called often) is checked once."""
    found, reported = [], set()
    for play, bound in _reads(sketch):
        files = {name: source for name, source in play.sources.items() if source.kind == "file" and source.config.get("columns")
                 and name not in bound and source.path is not None and source.path.is_file()}
        read_files = {name: read(source.path, source.config["columns"]) for name, source in files.items()}
        for name, source in files.items():
            if source.path in reported:
                continue
            reported.add(source.path)
            rows, wrong = read_files[name]
            wrong = [*wrong, *_references(source.config["columns"], rows, files, read_files)]
            found += [sentence(source.path, line, text) for line, text in sorted(wrong, key=lambda each: each[0])]
    return found


def _references(columns: dict, rows: list[tuple[int, dict]], files: dict, read_files: dict) -> list[tuple[int, str]]:
    """Each value of a column with `in:` that is not in the column it names, as (line, sentence)."""
    found = []
    for column, spec in columns.items():
        file, _, target = spec.get("in", "").partition(".")
        if file not in files:
            continue
        valid = {row.get(target) for _, row in read_files[file][0] if row.get(target) is not None}
        close = sorted(valid, key=str)[:NEAREST_FROM]
        wrong = [(line, row[column]) for line, row in rows if row.get(column) is not None and row[column] not in valid]
        found += [(line, f"{column}: {clipped(value)} is not in {files[file].path.name} column {target}"
                         f"{nearest(value, close) if place < NEAREST_FOR else ''}")
                  for place, (line, value) in enumerate(wrong)]
    return found
