"""Bronze layer: download half-hourly Enedis data, one JSON file per day."""
import json
from datetime import date
from pathlib import Path

import pandas as pd
import requests

BASE_URL = "https://data.enedis.fr/api/records/1.0/search/"
DATASET_ID = "bilan-electrique-demi-heure"
ROWS = 1000  # records per request
BRONZE_DIR = Path("data/bronze")


def fetch_day(day):
    """Return all records of one day, page by page."""
    records = []
    while True:
        params = {
            "dataset": DATASET_ID,
            "rows": ROWS,
            "start": len(records),
            "refine.horodate": day,
        }
        response = requests.get(BASE_URL, params=params, timeout=30)
        response.raise_for_status()
        page = response.json().get("records", [])
        records.extend(page)
        if len(page) < ROWS:
            return records


def save_day(records, day):
    """Save the raw records in data/bronze/YYYY/MM/DD/data.json."""
    folder = BRONZE_DIR.joinpath(*day.split("-"))
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "data.json", "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)


def run(start="2021-01-01", end=None):
    """Download every day from start to end (today by default)."""
    failed = []
    for d in pd.date_range(start, end or date.today(), freq="D"):
        day = d.strftime("%Y-%m-%d")
        try:
            records = fetch_day(day)
        except requests.exceptions.RequestException as error:
            print(f"{day}: request failed ({error})")
            failed.append(day)
            continue
        save_day(records, day)
        print(f"{day}: {len(records)} records")
    print(f"Finished. Days that failed: {failed or 'none'}")


if __name__ == "__main__":
    run()
