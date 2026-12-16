"""Load the list of sires from the DairyComp data into dairy.sires.

Source:   DairyComp
Target:   dairy.sires
Requires: sires
Rules:
  - An external ID, and an externaldatabase entry.
Idempotent: yes. ON CONFLICT DO NOTHING on (externalid, externaldatabaseid).
Rejects:  runs/<ts>/breeds_rejects.csv, one row per failure with a `reason` column.
Comments: This seems to run fairly cleanly, but there's clearly an issue with data entry
    in DairyComp. There are a number of different entries for some sires, like "KALAHARI"
    which appear with multiple NAAB codes and sometimes without the proper CADID.
"""

NAME = "sires"
REQUIRES = ()

import csv
import re

import duckdb

from ..db import connect, load_sql


def load(ctx) -> None:

    con = connect(ctx["connection"])

    SIRES = load_sql("insert_sires_no_conflict.sql")

    missedSires = []

    for csv_file in sorted(ctx["source"].rglob("sires.csv")):
        sire_csv = duckdb.read_csv(csv_file)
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

    with open(file=ctx["output"] / "missed_sires.csv", mode="w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["naab", "sire", "file", "error"])
        w.writerows(sorted(missedSires, key=lambda r: (str(r[0]) or "").lower()))
