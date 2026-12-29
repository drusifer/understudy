"""General stages that take their rule from the play: `map.sql` runs one owner-written SELECT over named pieces, and
`map.debian_rank` orders version texts by Debian's rules so that SQL can compare plain integers (DuckDB refuses a Python
function without numpy). They know nothing about what the pieces hold.
"""

from debian.debian_support import Version

from src.play.registry import Source, stage
from src.play.sql import query


@stage("map.sql")
async def sql(context, sources: list, sql: str, columns: dict | None = None) -> list[dict]:
    """The rows of one SELECT over the named pieces (each a table of its name), with every SELECT column kept, nulls too,
    in the SELECT's order. A piece with no rows, or one that must not be guessed from its rows, declares its columns:
    `columns: {piece: [names]}` (text) or `{piece: {name: type}}` with the types text, number, integer, boolean, date.
    Piece and column names must be plain names (letters, digits, `_`), because they are written into the SQL. Once the
    tables are loaded the connection shuts file access and locks it, so the SELECT cannot read or write any file."""
    tables = {name: await context.read(name) for name in sources}
    return query(context.directory, sql, tables, {**_declared(context.sketch, sources), **(columns or {})}, keep_nulls=True)


def _declared(sketch, names: list) -> dict[str, dict]:
    """The columns (name to type) of each named piece that is a stage file declaring `columns:`: its table's contract."""
    found = {}
    for name in names:
        source = sketch.sources.get(name)
        if source is not None and source.kind == "file" and source.config.get("columns"):
            found[name] = {column: spec.get("type", "text") for column, spec in source.config["columns"].items()}
    return found


@stage("map.debian_rank")
async def debian_rank(context, source: Source, field: str, into: str, by: str | None = None) -> list[dict]:
    """Each row of `source` plus `into`: the rank of its `field` (a Debian version) among the distinct versions of its
    `by` group (all rows without `by`); 1 is the lowest, and versions that compare equal share a rank."""
    rows = await context.read(source)
    ranks: dict = {}
    for group in dict.fromkeys(row[by] if by else None for row in rows):
        ordered = sorted({row[field] for row in rows if not by or row[by] == group}, key=Version)
        rank = 0
        for index, text in enumerate(ordered):
            rank += index == 0 or Version(text) != Version(ordered[index - 1])
            ranks[group, text] = rank
    return [{**row, into: ranks[row[by] if by else None, row[field]]} for row in rows]
