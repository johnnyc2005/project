'''Module 1: extract.py 
This module retrieves data from the Open-Meteo API
and saves data to data/raw/.
'''
import json
import os

import requests

#
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
START_DATE = "2015-12-01"
END_DATE = "2026-02-28"
DAILY_VARS = ["temperature_2m_max", "temperature_2m_min", "snowfall_sum", "precipitation_sum"]
RAW_DIR = "data/raw"


def get_json(url, params):
     response = requests.get(url, params = params, timeout = 30)
     response.raise_for_status()
     return response.json()

def find_city(name, state):
    params = {"name": name, "count": 10, "countryCode": "US"}
    results = get_json(GEOCODING_URL, params).get("results", [])
    for place in results:
        if place.get("admin1") == state:
            return place
    raise ValueError(f"Couldn't find {name}, {state}")

def get_weather(latitude, longitude):
    """Daily weather for one place, from START_DATE to END_DATE."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": ",".join(DAILY_VARS),
        "temperature_unit": "fahrenheit",
        "timezone": "America/New_York",
    }
    return get_json(ARCHIVE_URL, params)

def cached(filename, fetch):
    os.makedirs(RAW_DIR, exist_ok = True)
    path = os.path.join(RAW_DIR, filename)
    if os.path.exists(path):
        with open(path) as file:
            return json.load(file)
    data = fetch()
    with open(path, "w") as file:
        json.dump(data, file)
    return data

def fetch_city(name, state):
    """Find one city and download its weather. Both are saved to data/raw/."""
    slug = name.lower().replace(" ", "_")
    place = cached(f"place_{slug}.json", lambda: find_city(name, state))
    weather = cached(f"weather_{slug}.json",
                     lambda: get_weather(place["latitude"], place["longitude"]))
    return place, weather