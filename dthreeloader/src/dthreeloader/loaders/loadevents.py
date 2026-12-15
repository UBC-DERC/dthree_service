import pathlib

import psycopg as pg

raw = pathlib.Path("~/Documents/DERC-DATA/dairycompdecide/data/output")

with open(pathlib.Path("data/eventtypes.csv"), "r") as f:
    event_types = [line.strip().split(",") for line in f]

con = pg.connect("postgresql://appuser:apppassword@localhost:5436/appdb")

query = """
INSERT INTO dairy.dairyevents (eventtype, eventdescription, source)
VALUES (%s, %s, %s)
ON CONFLICT (eventtype, source) DO NOTHING;
"""

with con.cursor() as cur:
    for event_type in event_types:
        cur.execute(query, (event_type[0], event_type[1], event_type[2]))
    con.commit()

# Now load the actual events:
events = set()

for csv_file in raw.glob("events.csv"):
    with open(csv_file, "r") as f:
        for line in f:
            events.add(tuple(line.strip().split(",")))
