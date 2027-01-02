"""Writes the table on each page as a CSV file (data/<name>.csv), for readers, researchers and AI systems.

Only what the page itself shows goes in: never the unsettled or excluded cases. build_breaches.py and build_offline.py call write().
"""
import csv, os

BASE = "https://beest.batcoinz.com/data/"
TERMS = "Free to use with credit to Daniel Batten, batcoinz.com"   # Daniel, January 2, 2027


def write(name, rows, columns):
    """columns: {heading: function of one entry}. Returns the schema.org record of the file."""
    os.makedirs("data", exist_ok=True)
    with open(f"data/{name}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns)
        for e in rows:
            w.writerow(["" if v is None else v for v in (c(e) for c in columns.values())])
    return {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{BASE}{name}.csv"}


def credit(title, url):
    return f"Daniel Batten, “{title}”, {url}"
