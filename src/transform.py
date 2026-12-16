"""Silver layer: clean the raw data and store it in SQLite."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

BRONZE_DIR = Path("data/bronze")
SILVER_DB = Path("data/silver/energy.db")
COLUMNS = {
    "production_photovoltaique": "pv_w",
    "production_eolien": "wind_w",
    "production_totale": "total_w",
}


def load_bronze():
    """Read all daily JSON files into one table."""
    rows = []
    for path in sorted(BRONZE_DIR.rglob("data.json")):
        with open(path, encoding="utf-8") as f:
            for record in json.load(f):
                fields = record.get("fields", {})
                row = {new: fields.get(old) for old, new in COLUMNS.items()}
                row["timestamp"] = fields.get("horodate")
                row["updated"] = record.get("record_timestamp")
                rows.append(row)
    return pd.DataFrame(rows, columns=["timestamp", *COLUMNS.values(), "updated"])


def clean(df):
    """Convert dates and keep one record (the newest) per half-hour."""
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    df = df.dropna(subset=["timestamp"]).sort_values(["timestamp", "updated"])
    before = len(df)
    df = df.drop_duplicates(subset="timestamp", keep="last")
    print(f"Records: {before}, duplicates removed: {before - len(df)}")
    return df.drop(columns="updated").reset_index(drop=True)


def run():
    raw = load_bronze()
    if raw.empty:
        raise SystemExit("No data in data/bronze. Run src/extract.py first.")
    df = clean(raw)
    df["timestamp"] = df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
    SILVER_DB.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(SILVER_DB)) as conn:
        df.to_sql("production", conn, if_exists="replace", index=False)
    print(f"Saved {len(df)} records in {SILVER_DB}")


if __name__ == "__main__":
    run()
