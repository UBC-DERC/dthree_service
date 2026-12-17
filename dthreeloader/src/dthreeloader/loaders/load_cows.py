"""Load the list of cows from the DairyComp data into dairy.cows.

Source:   DairyComp
Target:   dairy.cows
Requires: cows
Rules:
  - An external ID, and an externaldatabase entry.
Idempotent: yes. ON CONFLICT DO NOTHING on (cadid, localcowid, cowschemeid).
Rejects:  runs/<ts>/cows_rejects.csv, one row per failure with a `reason` column.
Comments: This seems to run fairly cleanly, but there's clearly an issue with data entry
    in DairyComp. It looks like the same cow may be entered in multiple times. We also have
    added a separate table called `alternatecowentries` to deal with records that have local IDs
    or CADIDs that don't match the expected scheme. For example, early records used "PHOTO",
    and some records seem to be duplicated.
"""

NAME = "cows"
REQUIRES = ()

import csv
import re

import duckdb
from psycopg.errors import (CheckViolation, InvalidTextRepresentation, UniqueViolation)

from ..db import connect, load_sql


def load(ctx) -> None:

    con = connect(ctx["connection"])

    INSERTCOW = load_sql("insert_cow_with_valid_id.sql")

    INSERTCOWALT = load_sql(name="insert_alternate_cow_data.sql")

    alternateCows = []
    failedRows=[]

    for csv_file in sorted(ctx["source"].rglob("cows.csv")):
        cows_csv = duckdb.read_csv(csv_file)

        cows = duckdb.sql("""
        SELECT DISTINCT c.CREG, TAG, 'CADID', BDAT
        FROM cows_csv c
        """).to_dicts()
        if cows:
            for i in cows:
                # We transform or None the cadid and eartag because we want those tables to
                # have strict constraints, so they will have "NULL" values in the actual
                # cows table if the values don't conform.
                # To support this, there is a second table, `alternatecowentries` that has
                # more flexible rules for the cadid and tag. 
                cadid = (
                    i.get("CREG")
                    if re.match(r"^124000[0-2][0-9]{8}$", i.get("CREG") or "")
                    else None
                )
                eartag = (
                    i.get("TAG") if re.match(r"^[0-9]{1,4}$", i.get("TAG") or "") else None
                )
                birthday = (
                    i.get("BDAT")
                )
                with con.cursor() as cur:
                    try:
                        # First we insert the cow into the main table. We've already set the localcowid and the
                        # eartag to None if they don't match the expected patterns, so we can safely insert them
                        # to get the DB level "safe" cow identifier.
                        cur.execute(INSERTCOW, params=(cadid, eartag, "CADID", birthday))
                        entry = cur.fetchone()
                        uniquecowid = entry[0] if entry else None
                        if uniquecowid:
                            i["uniquecowid"] = uniquecowid
                        else:
                            i["uniquecowid"] = None
                        if (cadid is None or eartag is None) and uniquecowid:
                            # If either the cadid or the eartag is None, we insert the cow into the alternate table.
                            # But, we don't get a returning if the cow has already been entered.
                            cur.execute(
                                INSERTCOWALT,
                                (uniquecowid, i.get("CREG", None), i.get("TAG", None), "CADID"),
                            )
                            con.commit()
                        else:
                            i["error"] = "Cow has no valid IDs."
                    except (CheckViolation, UniqueViolation) as e:
                        print(f"Error occurred while processing row from {str(csv_file)}: {e}")
                        i["error"] = str(e)
                        i["file"] = str(csv_file)
                        failedRows.append(i)
                        con.rollback()
                    except Exception as e:
                        print(
                            f"Unexpected error occurred while processing row from {str(csv_file)}: {e}"
                        )
                        i["error"] = str(e)
                        i["file"] = str(csv_file)
                        failedRows.append(i)
                        con.rollback()

    with open(file=ctx["output"] / "missed_cows.csv", mode="w", newline="") as f:
        w = csv.writer(f)
        w.writerow([cadid, localcowid, cowschemeid, birthdate, error, file])
        w.writerows(sorted(failedRows, key=lambda r: (str(r[0]) or "").lower()))
