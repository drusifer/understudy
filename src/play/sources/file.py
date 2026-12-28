"""A file source: JSONL, one record per line, or CSV with a header row."""

import csv
import json
from pathlib import Path


def numbered_jsonl(path: Path) -> tuple[list[tuple[int, dict]], list[tuple[int, str]]]:
    """The records of a JSONL file with their line numbers, and the lines that are not records as (line, what is wrong)."""
    rows, bad = [], []
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            bad.append((number, f"is not valid JSON: {error.msg}"))
            continue
        except RecursionError:
            bad.append((number, "is nested too deeply"))
            continue
        if isinstance(row, dict):
            rows.append((number, row))
        else:
            bad.append((number, "is not a JSON object"))
    return rows, bad


def read_jsonl(path: Path) -> list[dict]:
    rows, bad = numbered_jsonl(path)
    if bad:
        raise ValueError(f"{path} line {bad[0][0]} {bad[0][1]}")
    return [row for _, row in rows]


def numbered_csv(path: Path) -> tuple[list[str], list[tuple[int, dict]]]:
    """A CSV file's header names and its rows, each with the line it starts on (the header is line 1). A short row has
    no key for the cells it lacks; blank lines are skipped."""
    try:
        with Path(path).open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            names = next(reader, [])
            rows = []
            while True:
                before = reader.line_num
                cells = next(reader, None)
                if cells is None:
                    return names, rows
                if cells:
                    rows.append((before + 1, dict(zip(names, cells, strict=False))))
    except (csv.Error, UnicodeDecodeError) as error:
        raise ValueError(f"{path} is not a readable CSV file: {error}") from error


def numbered_rows(path: Path) -> tuple[list[str], list[tuple[int, dict]], list[tuple[int, str]]]:
    """The field names a file has, its rows with their line numbers, and its lines that are not rows as (line, what is
    wrong): CSV when the name ends in `.csv`, else JSONL (whose names are every key any record has, in order of first
    appearance)."""
    if Path(path).suffix == ".csv":
        return (*numbered_csv(path), [])
    rows, bad = numbered_jsonl(path)
    return list(dict.fromkeys(key for _, row in rows for key in row)), rows, bad


def read_csv(path: Path) -> list[dict]:
    """A CSV file: the header row names the fields, every value is text."""
    try:
        with Path(path).open(encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))
    except (csv.Error, UnicodeDecodeError) as error:
        raise ValueError(f"{path} is not a readable CSV file: {error}") from error


def read_rows(path: Path) -> list[dict]:
    """The rows of a file source: CSV when the name ends in `.csv`, otherwise JSONL."""
    return read_csv(path) if Path(path).suffix == ".csv" else read_jsonl(path)
