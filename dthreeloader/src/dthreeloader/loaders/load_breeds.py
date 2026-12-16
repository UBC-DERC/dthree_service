"""Load cattle breeds from the Livestock Breed Ontology into dairy.cattlebreeds.

Source:   http://purl.obolibrary.org/obo/LBO_0000001
Target:   dairy.cattlebreeds
Requires: cattlebreeds
Rules:
  - An external ID, and an externaldatabase entry.
Idempotent: yes. ON CONFLICT DO NOTHING on (externalid, externaldatabaseid).
Rejects:  runs/<ts>/breeds_rejects.csv, one row per failure with a `reason` column.
Comments: Working through the datasets shows inconsistencies within IDs and other fields.
"""

import csv
from urllib.parse import quote

import requests

from ..db import connect, load_sql

NAME = "breeds"
REQUIRES = ()


def load(ctx) -> None:

    API = "https://data.bioontology.org"
    KEY = ctx["api_key"]
    ROOT = "http://purl.obolibrary.org/obo/LBO_0000001"  # cattle breed; LBO_0000000 = all breeds

    con = connect(ctx["connection"])

    INSERT_LBO = load_sql("insert_external_database.sql")
    with con.cursor() as cur:
        _ = cur.execute(
            INSERT_LBO,
            (
                "LBO",
                "Livestock Breed Ontology",
                "https://bioportal.bioontology.org/ontologies/LBO",
                "http://purl.obolibrary.org/obo/{identifier}",
            ),
        )
        query_result = cur.fetchone()
        if query_result:
            externaldbid = query_result[0]
        else:
            raise ValueError("The external database could not be added properly.")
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
                        c.get("prefLabel"),
                        c["@id"].split("/")[-1],
                        c.get("synonym", []),
                        externaldbid,
                    )
                )
        if not data.get("nextPage"):
            break
        params["page"] = data["nextPage"]

    with open(file=ctx["output"] / "cattle_breeds.csv", mode="w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lbo_id", "label", "synonyms", "externaldatabaseid"])
        w.writerows(sorted(rows, key=lambda r: ";".join(r[2] or "").lower()))

    # Insert breed names into the database, ignoring duplicates based on the breed id and database.
    INSERT_BREED = load_sql("insert_breeds.sql")

    for i in rows:
        with con.cursor() as cur:
            cur.execute(INSERT_BREED, i)
            con.commit()
    con.close()
