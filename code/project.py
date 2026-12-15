'''project.py — run the whole pipeline (extract, transform, save),
then open the Streamlit dashboard.

Run it from this folder:  python project.py
'''
import os
import subprocess
import sys

import pandas as pd

from extract import fetch_city
from tables import add_season, clean, combine, summarise_winters, weather_to_frame

# (label we show, name to search for, state it must be in)
CITIES = [
    ("Syracuse", "Syracuse", "New York"),
    ("Buffalo", "Buffalo", "New York"),
    ("Monticello", "Monticello", "New York"),
    ("Montauk", "Montauk", "New York"),
    ("New York City", "New York", "New York"),
]
WODIR = "data/processed"


def run():
    """Get every city, build the tables, save them as CSVs."""
    # 1. Extract: one city at a time
    places, frames = [], []
    for label, name, state in CITIES:
        print(f"Getting {label}...")
        place, weather = fetch_city(name, state)
        places.append({"city": label,
                       "latitude": place["latitude"],
                       "longitude": place["longitude"],
                       "elevation_ft": round(place.get("elevation", 0) * 3.28)})
        frames.append(weather_to_frame(weather, label))

    # 2. Transform: stack the cities (concat), then clean and summarise
    city_table = pd.DataFrame(places)
    daily = add_season(clean(combine(frames)))
    summary = summarise_winters(daily).merge(city_table, on="city", how="left")

    # 3. Save
    os.makedirs(WODIR, exist_ok=True)
    daily.to_csv(f"{WODIR}/daily_weather.csv", index=False)
    summary.to_csv(f"{WODIR}/winter_summary.csv", index=False)
    city_table.to_csv(f"{WODIR}/cities.csv", index=False)
    print(f"Saved {len(daily):,} winter days and {len(summary)} city-winters.")


def open_dashboard():
    """Start the Streamlit dashboard (stop it with Ctrl+C)."""
    dashboard = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard.py")
    subprocess.run([sys.executable, "-m", "streamlit", "run", dashboard,
                    "--server.port", "28502"])


if __name__ == "__main__":
    run()
    open_dashboard()