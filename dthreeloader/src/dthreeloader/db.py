import os
from importlib.resources import files
from typing import LiteralString, cast

import psycopg
from dotenv import load_dotenv


def connect() -> psycopg.Connection:
    load_dotenv()
    return psycopg.connect(os.environ["CONNECT"])


def load_sql(name: str) -> LiteralString:
    return cast(
        typ=LiteralString,
        val=files("dthreeloader").joinpath("sql", name).read_text(encoding="utf-8"),
    )
