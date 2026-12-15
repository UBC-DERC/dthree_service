"""Load the list of sires from the DairyComp data into dairy.sires.

Source:   DairyComp
Target:   dairy.sires
Requires: sires
Rules:
  - An external ID, and an externaldatabase entry.
Idempotent: yes. ON CONFLICT DO NOTHING on (externalid, externaldatabaseid).
Rejects:  runs/<ts>/breeds_rejects.csv, one row per failure with a `reason` column.
Comments: This seems to run fairly cleanly.
"""

import pathlib
import re

import duckdb
import psycopg as pg
from psycopg import sql

from .load_sql import load_sql

raw = pathlib.Path("/home/simon/Documents/DERC_DATA/dairycompdecode/data/output")
if not raw.is_dir():
    raise FileNotFoundError(raw)

SIRES = sql.SQL(load_sql("import_sires.sql"))

print("Registering connection.")
con = pg.connect("postgresql://appuser:apppassword@localhost:5436/appdb")

missedSires = []

for csv_file in sorted(raw.rglob("sires.csv")):
    sire_csv = duckdb.read_csv(str(csv_file))
    sires = duckdb.sql("SELECT naab, name, registration, breed FROM sire_csv")
    if sires:
        sire_data = sires.fetchall()
        for i in sire_data:
            if re.match(r"^[A-Z]+(\.[SB]?)*$", i[0]):
                i = (None, i[0], i[2], i[3])
                forFile = {
                    "naab": i[0],
                    "sire": i[1],
                    "file": csv_file,
                    "error": "Sire entered in wrong cell.",
                }
                missedSires.append(forFile)
            with con.cursor() as cur:
                cur.execute(SIRES, i)
                con.commit()
