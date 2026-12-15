import csv
import json
import pathlib

raw = pathlib.Path("/home/simon/Documents/DERC_DATA/dairycompdecode/data/output")
if not raw.is_dir():
    raise FileNotFoundError(raw)

events = []
for csv_file in sorted(raw.rglob("events.csv")):
    with open(csv_file, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            events.append(row | {"_file": str(csv_file)})

eventcodes = set()

for i in events:
    result = json.dumps({"code": i.get("code"), "event": i.get("event")})
    eventcodes.add(result)

cleanEvents = [json.loads(code) for code in eventcodes]

with open("clean_events_insert.csv", "w", newline="", encoding="utf-8") as f:
    if cleanEvents:
        writer = csv.DictWriter(f, fieldnames=cleanEvents[0].keys())
        writer.writeheader()
        writer.writerows(cleanEvents)
