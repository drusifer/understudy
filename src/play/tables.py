"""Rows as the text of a written file: `csv`, an aligned `text` table, or `jsonl` (one object a line)."""

import csv
import io
import json

FORMATS = ("csv", "text", "jsonl")


def cell(value) -> str:
    """A value as written in a file or a printed line: null is empty, a boolean is `true` or `false`."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def render(rows: list[dict], format: str, columns: list[str] | None) -> str:
    """The file's text. `csv` and `text` write `columns` in order (a header even with no rows); null is an empty cell."""
    if format == "jsonl":
        return "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
    table = [[cell(row.get(name)) for name in columns] for row in rows]
    if format == "csv":
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(table)
        return out.getvalue()
    widths = [max([len(name), *(len(line[i]) for line in table)]) for i, name in enumerate(columns)]
    lines = [list(columns), ["-" * width for width in widths], *table]
    return "".join("  ".join(cell.ljust(width) for cell, width in zip(line, widths, strict=True)).rstrip() + "\n" for line in lines)
