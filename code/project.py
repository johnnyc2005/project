'''pipeline.py — run the whole pipeline: extract, transform, save.

Run it from this folder:  python pipeline.py
'''
import os

import pandas as pd

from extract import fetch_city
from tables import add_season, clean, combine, summarise_winters, weather_to_frame

# (label we show, name to search for, state it must be in)
cities = [
    ("Syracuse", "Syracuse", "New York"),
    ("Buffalo", "Buffalo", "New York"),
    ("Monticello", "Monticello", "New York"),
    ("Montauk", "Montauk", "New York"),
    ("New York City", "New York", "New York"),
]
wodir = "data/processed"


def run():
    """Get every city, build the tables, save them as CSVs."""
    # 1. Extract: one city at a time
    places, frames = [], []
    for label, name, state in cities:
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
    os.makedirs(wodir, exist_ok=True)
    daily.to_csv(f"{wodir}/daily_weather.csv", index=False)
    summary.to_csv(f"{wodir}/winter_summary.csv", index=False)
    city_table.to_csv(f"{wodir}/cities.csv", index=False)
    print(f"Saved {len(daily):,} winter days and {len(summary)} city-winters.")


if __name__ == "__main__":
    run()