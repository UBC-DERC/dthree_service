import csv
import pathlib
import re

import duckdb
import psycopg as pg
from psycopg.errors import CheckViolation, UniqueViolation

raw = pathlib.Path("/home/simon/Documents/DERC_DATA/dairycompdecode/data/output")
if not raw.is_dir():
    raise FileNotFoundError(raw)

cows = []
for csv_file in sorted(raw.rglob("cows.csv")):
    folder = csv_file.parent
    events_file = folder / "events.csv"
    if not events_file.exists():
        print(f"Skipping {folder}: no events.csv")
        continue
    cows = duckdb.read_csv(str(csv_file))
    events = duckdb.read_csv(str(events_file))
    break

cow_clean = duckdb.sql(
    query="""
    SELECT DISTINCT c.CREG, TAG, 'CADID', BDAT, DREG, SIRE
    FROM cows c
    """
).fetchall()


FINDCOW = """SELECT uniquecowid
             FROM dairy.cows
             WHERE cadid = %s
                AND localcowid = %s
                AND cowschemeid = %s
             """

INSERTCOW = """
            INSERT INTO dairy.cows (cadid, localcowid, cowschemeid, birthdate, damid, sire)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING uniquecowid;
            """

print("Registering connection.")
con = pg.connect("postgresql://appuser:apppassword@localhost:5436/appdb")

for i in cow_clean:
    with con.cursor() as cur:
        cur.execute(FINDCOW, params=(i[0], i[2], i[1]))
        entry = cur.fetchall()
        uniquecowid = entry[0] if entry else None
        if uniquecowid:
            continue
        else:
            cur.execute(query=INSERTCOW, params=(i[0], i[1], i[2], i[3], i[4], i[5]))
            con.commit()

# Insert cows into the database, ignoring duplicates based on the unique cow ID.
INSERTCOW = """
            INSERT INTO dairy.cows (cadid, localcowid, cowschemeid)
            VALUES (%s, %s, %s)
            ON CONFLICT (cadid, localcowid, cowschemeid) DO NOTHING
            RETURNING uniquecowid;
            """

INSERTCOWALT = """
            INSERT INTO dairy.alternatecowentries (uniquecowid, alternatecadid, alternatelocalcowid, cowschemeid)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (uniquecowid, alternatecadid, alternatelocalcowid, cowschemeid) DO NOTHING;
            """

failedRows = []

for cow in cows:
    cow["error"] = None
    cadid = (
        cow.get("CREG", "")
        if re.match(r"^124000[0-2][0-9]{8}$", cow.get("CREG", ""))
        else None
    )
    eartag = (
        cow.get("TAG", "") if re.match(r"^[0-9]{1,4}$", cow.get("TAG", "")) else None
    )
    with con.cursor() as cur:
        try:
            # First we insert the cow into the main table. We've already set the localcowid and the
            # eartag to None if they don't match the expected patterns, so we can safely insert them
            # to get the DB level "safe" cow identifier.
            cur.execute(INSERTCOW, params=(cadid, eartag, "CADID"))
            entry = cur.fetchone()
            uniquecowid = entry[0] if entry else None
            if uniquecowid:
                cow["uniquecowid"] = uniquecowid
            else:
                cow["uniquecowid"] = None
            if (cadid is None or eartag is None) and uniquecowid:
                # If either the cadid or the eartag is None, we insert the cow into the alternate table.
                # But, we don't get a returning if the cow has already been entered.
                cur.execute(
                    INSERTCOWALT,
                    (uniquecowid, cow.get("CREG", None), cow.get("TAG", None), "CADID"),
                )
                con.commit()
            else:
                cow["error"] = "Cow has no valid IDs."
        except (CheckViolation, UniqueViolation) as e:
            print(f"Error occurred while processing row from {cow['_file']}: {e}")
            cow["error"] = str(e)
            failedRows.append(cow)
            con.rollback()
        except Exception as e:
            print(
                f"Unexpected error occurred while processing row from {cow['_file']}: {e}"
            )
            cow["error"] = str(e)
            failedRows.append(cow)
            con.rollback()

goodRows = [cow for cow in cows if cow.get("uniquecowid")]

failkeys = {i for k in failedRows for i in list(k.keys())}

goodkeys = {i for k in goodRows for i in list(k.keys())}

with open("failed_rows_cow_insert.csv", "w", newline="", encoding="utf-8") as f:
    if failedRows:
        writer = csv.DictWriter(f, fieldnames=failkeys)
        writer.writeheader()
        writer.writerows(failedRows)


with open("written_rows_cow_insert.csv", "w", newline="", encoding="utf-8") as f:
    if goodRows:
        writer = csv.DictWriter(f, fieldnames=goodkeys)
        writer.writeheader()
        writer.writerows(goodRows)


# Update with the damid:
query = """
UPDATE dairy.cows
SET damid = (SELECT uniquecowid FROM dairy.cows WHERE cadid = %s AND cowschemeid = %s)
WHERE uniquecowid = (SELECT uniquecowid FROM dairy.cows WHERE cadid = %s AND localcowid = %s AND cowschemeid = %s)
"""

failedRows = []

for cow in goodRows:
    cow["error"] = None
    cadid = (
        cow.get("CREG", "")
        if re.match(r"^124000[0-2][0-9]{8}$", cow.get("CREG", ""))
        else None
    )
    eartag = (
        cow.get("TAG", "") if re.match(r"^[0-9]{1,4}$", cow.get("TAG", "")) else None
    )
    dadid = (
        cow.get("DREG", "")
        if re.match(r"^124000[0-2][0-9]{8}$", cow.get("DREG", ""))
        else None
    )
    if dadid is None:
        cow["error"] = (
            "Cannot append dam ID, none registered for this cow (or damid is improperly formatted)."
        )
        failedRows.append(cow)
    with con.cursor() as cur:
        try:
            cur.execute(query, (dadid, "CADID", cadid, eartag, "CADID"))
            con.commit()
        except Exception as e:
            print(f"Error occurred while processing row from {cow['_file']}: {e}")
            cow["error"] = str(e)
            failedRows.append(cow)
            con.rollback()

failkeys = {i for k in failedRows for i in list(k.keys())}

with open("failed_rows_dam_insert.csv", "w", newline="", encoding="utf-8") as f:
    if failedRows:
        writer = csv.DictWriter(f, fieldnames=failkeys)
        writer.writeheader()
        writer.writerows(failedRows)


# Update with the birthdate:
query = """
UPDATE dairy.cows
SET birthdate = %s
WHERE uniquecowid = (SELECT uniquecowid FROM dairy.cows WHERE cadid = %s AND localcowid = %s AND cowschemeid = %s)
"""

failedRows = []

for cow in goodRows:
    if cow.get("BDAT", None) is None:
        cow["error"] = "Cannot append birthdate, none registered for this cow."
        failedRows.append(cow)
    with con.cursor() as cur:
        try:
            cur.execute(
                query,
                (
                    cow.get("BDAT", None),
                    cow.get("CREG", None),
                    cow.get("TAG", None),
                    "CADID",
                ),
            )
            con.commit()
        except Exception as e:
            print(f"Error occurred while processing row from {cow['_file']}: {e}")
            cow["error"] = str(e)
            failedRows.append(cow)
            con.rollback()

failkeys = {i for k in failedRows for i in list(k.keys())}

with open("failed_rows_birthdate_insert.csv", "w", newline="", encoding="utf-8") as f:
    if failedRows:
        writer = csv.DictWriter(f, fieldnames=failkeys)
        writer.writeheader()
        writer.writerows(failedRows)
