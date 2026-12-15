from importlib.resources import files
from typing import LiteralString, cast

import psycopg


def connect(connection) -> psycopg.Connection:
    return psycopg.connect(connection)


def load_sql(name: str) -> LiteralString:
    return cast(
        typ=LiteralString,
        val=files("dthreeloader").joinpath("sql", name).read_text(encoding="utf-8"),
    )
