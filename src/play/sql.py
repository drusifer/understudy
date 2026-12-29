"""Stage SQL runs on DuckDB, in the run's own database (`run.duckdb`), so a run can be inspected afterwards."""

import json
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import duckdb


def plain(value):
    """A DuckDB value as JSON-ready: decimals as floats, dates as ISO text, lists element by element."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, list):
        return [plain(item) for item in value]
    return value


TYPES = {"text": "VARCHAR", "number": "DOUBLE", "integer": "BIGINT", "boolean": "BOOLEAN", "date": "DATE"}


NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def name_problem(name) -> str | None:
    """Why `name` cannot be a table or column name in a stage's SQL, or None. Names are written into the SQL text before the
    SELECT runs, so only plain names are allowed."""
    return None if isinstance(name, str) and NAME.fullmatch(name) else \
        f"{name!r} is not a name a SELECT can use (letters, digits and _, not starting with a digit)"


def table_columns(name: str, declared: list | dict) -> dict[str, str]:
    """A piece's declared columns (a list of names, all text, or a name-to-type mapping) as DuckDB types."""
    given = {each: "text" for each in declared} if isinstance(declared, list) else declared
    for column in given:
        if problem := name_problem(column):
            raise ValueError(f"{name}: column {problem}")
    for column, kind in given.items():
        if kind not in TYPES:
            raise ValueError(f"{name}.{column}: {kind!r} is not a column type; one of {', '.join(TYPES)}")
    return {column: TYPES[kind] for column, kind in given.items()}


def load(connection, staged: Path, name: str, rows: list[dict], declared: list | dict | None) -> None:
    """Make the table `name` from `rows`, typed by `declared` columns, else by what the rows hold (an empty piece must
    declare). The rows are staged in the file `staged`, which the caller names, never the piece."""
    if problem := name_problem(name):
        raise ValueError(f"piece {problem}")
    if declared is None and not rows:
        raise ValueError(f"{name!r} has no rows, so its columns are unknown: declare them under columns")
    types = table_columns(name, declared) if declared is not None else {}
    staged.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    quoted = str(staged).replace("'", "''")
    if declared is None:
        source = f"read_json_auto('{quoted}')"
    else:
        listed = ", ".join(f'"{column}": \'{kind}\'' for column, kind in types.items())
        source = f"read_json('{quoted}', columns = {{{listed}}})"
    connection.execute(f'CREATE OR REPLACE TABLE "{name}" AS SELECT * FROM {source}')
    staged.unlink()


def query(directory: Path, sql: str, tables: dict[str, list[dict]], columns: dict | None = None,
          keep_nulls: bool = False) -> list[dict]:
    """Load each named table from its rows, run the SQL on one thread with file access shut, and return its rows as dicts
    (None values dropped unless `keep_nulls`). `columns` declares a table's columns (see `table_columns`)."""
    with duckdb.connect(str(directory / "run.duckdb")) as connection:
        connection.execute("SET threads = 1")
        for number, (name, rows) in enumerate(tables.items()):
            load(connection, directory / f".stage-{number}.jsonl", name, rows, (columns or {}).get(name))
        connection.execute("SET enable_external_access = false")
        connection.execute("SET lock_configuration = true")
        cursor = connection.execute(sql)
        names = [column[0] for column in cursor.description]
        rows = [dict(zip(names, (plain(v) for v in row), strict=True)) for row in cursor.fetchall()]
    return rows if keep_nulls else [{k: v for k, v in row.items() if v is not None} for row in rows]
