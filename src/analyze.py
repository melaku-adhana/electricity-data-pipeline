"""Gold layer: data quality and seasonal statistics."""
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

SILVER_DB = Path("data/silver/energy.db")
GOLD_DB = Path("data/gold/energy_stats.db")
SOURCES = {"pv_w": "pv", "wind_w": "wind", "total_w": "total"}
SEASONS = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Spring", 4: "Spring", 5: "Spring",
    6: "Summer", 7: "Summer", 8: "Summer",
    9: "Autumn", 10: "Autumn", 11: "Autumn",
}


def load_silver():
    with closing(sqlite3.connect(SILVER_DB)) as conn:
        return pd.read_sql("SELECT * FROM production", conn, parse_dates=["timestamp"])


def data_health(df):
    """Compare the number of half-hours found with the number expected."""
    first, last = df["timestamp"].min(), df["timestamp"].max()
    expected = int((last - first) / pd.Timedelta(minutes=30)) + 1
    found = df["timestamp"].nunique()
    return pd.DataFrame([{
        "first": str(first), "last": str(last), "expected": expected,
        "found": found, "missing_percent": 100 * (1 - found / expected),
    }])


def seasonal_stats(df, column):
    """Minimum and maximum power in MW for each calendar year and season."""
    season = df["timestamp"].dt.month.map(SEASONS).rename("season")
    year = df["timestamp"].dt.year.rename("year")
    stats = (df[column] / 1e6).groupby([year, season]).agg(["min", "max"])
    return stats.rename(columns={"min": "min_mw", "max": "max_mw"}).reset_index()


def run():
    df = load_silver()
    GOLD_DB.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(GOLD_DB)) as conn:
        health = data_health(df)
        health.to_sql("data_health", conn, if_exists="replace", index=False)
        print(health.to_string(index=False))
        for column, name in SOURCES.items():
            stats = seasonal_stats(df, column)
            stats.to_sql(f"{name}_stats", conn, if_exists="replace", index=False)
            print(f"\n{name}\n{stats.to_string(index=False)}")


if __name__ == "__main__":
    run()
