'''Module 1: extract.py 
This module retrieves data from the Open-Meteo API
and saves data to data/raw/.
'''
import json
import os

import requests

from .settings import (ARCHIVE_URL, DAILY_VARS, END_DATE, GEOCODING_URL, RAW_DIR, START_DATE)

def get_json(url, params):
     response = requests.get(url, params = params, timeout = 30)
     response.raise_for_status()
     return response.json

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

