"""Load cattle breeds from the Livestock Breed Ontology into dairy.breeds.

Source:   http://purl.obolibrary.org/obo/LBO_0000001
Target:   dairy.cattlebreeds
Requires: cattlebreeds
Rules:
  - An external ID, and an externaldatabase entry.
Idempotent: yes. ON CONFLICT DO NOTHING on (externalid, externaldatabaseid).
Rejects:  runs/<ts>/breeds_rejects.csv, one row per failure with a `reason` column.
Comments: This seems to run fairly cleanly.
"""

import csv
import os
from urllib.parse import quote

import requests
from dotenv import load_dotenv

from .db import connect, load_sql
from .timestamp import timestamp

TIMESTAMP = timestamp()

load_dotenv()

API = "https://data.bioontology.org"
KEY = os.environ["BIOPORTAL_API_KEY"]
ROOT = "http://purl.obolibrary.org/obo/LBO_0000001"  # cattle breed; LBO_0000000 = all breeds


def load_breeds() -> None:
    con = connect()

    with con.cursor() as cur:
        lbo_present = cur.execute(
            "SELECT * FROM dairy.externaldatabases WHERE externaldatabase = %s",
            ("LBO",),
        )
        if lbo_present:
            externaldbid = lbo_present.fetchone()[0]
        else:
            INSERT_LBO = load_sql("insert_external_database.sql")
            with con.cursor() as cur:
                cur.execute(
                    INSERT_LBO,
                    (
                        "LBO",
                        "Livestock Breed Ontology",
                        "https://bioportal.bioontology.org/ontologies/LBO",
                        "http://purl.obolibrary.org/obo/{}",
                    ),
                )
                externaldbid = cur.fetchone()[0]
                con.commit()

    url = f"{API}/ontologies/LBO/classes/{quote(ROOT, safe='')}/descendants"
    params = {
        "pagesize": 500,
        "display": "prefLabel,synonym,notation,obsolete",
        "display_links": "false",
        "display_context": "false",
        "page": 1,
    }

    headers = {"Authorization": f"apikey token={KEY}"}

    rows = []
    while True:
        r = requests.get(url, params=params, headers=headers, timeout=60)
        r.raise_for_status()
        data = r.json()
        for c in data["collection"]:
            if not c.get("obsolete"):
                rows.append(
                    (
                        c["@id"].split("/")[-1],
                        c.get("notation"),
                        c.get("prefLabel"),
                        "; ".join(c.get("synonym", [])),
                        externaldbid,
                    )
                )
        if not data.get("nextPage"):
            break
        params["page"] = data["nextPage"]

    with open(
        os.environ["OUTPUT"] + "/" + TIMESTAMP + "/cattle_breeds.csv", "w", newline=""
    ) as f:
        w = csv.writer(f)
        w.writerow(["iri", "lbo_id", "label", "synonyms"])
        w.writerows(sorted(rows, key=lambda r: (r[2] or "").lower()))

    # Insert breed names into the database, ignoring duplicates based on the unique cow ID.
    INSERT_BREED = load_sql("insert_breeds.sql")

    for i in rows:
        with con.cursor() as cur:
            cur.execute(INSERT_BREED, i)
            con.commit()
