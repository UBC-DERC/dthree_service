import pathlib
import psycopg as pg
import csv

raw = pathlib.Path("/home/simon/Documents/DERC_DATA/dairycompdecode/data/output")
if not raw.is_dir():
    raise FileNotFoundError(raw)

cows = []
for csv_file in sorted(raw.rglob("cows.csv")):
    with open(csv_file, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            cows.append(row | {"_file": str(csv_file)})

print("Registering connection.")
con = pg.connect("postgresql://appuser:apppassword@localhost:5436/appdb")


# Insert cows into the database, ignoring duplicates based on the unique cow ID.
query = """
INSERT INTO dairy.cows (cadid, localcowid, cowschemeid)
VALUES (%s, %s, %s)
ON CONFLICT (cadid, cowschemeid) DO NOTHING;
"""

failedRows = []

with con.cursor() as cur:
    for cow in cows:
        try:
            cur.execute(query, (cow.get("CREG", None), cow.get("TAG"), "CADID"))
            con.commit()
        except Exception as e:
            # print(f"Error occurred while processing row from {cow['_file']}: {e}")
            cow["error"] = str(e)
            failedRows.append(cow)
            con.rollback()

failkeys = {i for k in failedRows for i in list(k.keys())}

with open("failed_rows_cow_insert.csv", "w", newline="", encoding="utf-8") as f:
    if failedRows:
        writer = csv.DictWriter(f, fieldnames=failkeys)
        writer.writeheader()
        writer.writerows(failedRows)

# Update with the damid:
query = """
UPDATE dairy.cows
SET damid = (SELECT uniquecowid FROM dairy.cows WHERE cadid = %s AND cowschemeid = %s)
WHERE uniquecowid = (SELECT uniquecowid FROM dairy.cows WHERE cadid = %s AND cowschemeid = %s)
"""

failedRows = []

with con.cursor() as cur:
    for cow in cows:
        try:
            cur.execute(query, (cow.get("DREG", None), "CADID",cow.get("CREG", None), "CADID"))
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
