import pandas as pd

WINTER_MONTHS = [12, 1, 2]
SNOW_DAY_INCHES = 1.0
COLUMN_NAMES = {"time": "date", "temperature_2m_max": "high_f", "temperature_2m_min": "low_f", "snowfall_sum": "snow_in", "precipitation_sum": "precip_in"}


def weather_to_frame(weather, city):
    frame = pd.DataFrame(weather["daily"]).rename(columns=COLUMN_NAMES)
    frame["date"] = pd.to_datetime(frame["date"])
    frame["snow_in"] = (frame["snow_in"] / 2.54).round(2)      # cm -> inches
    frame["precip_in"] = (frame["precip_in"] / 25.4).round(2)  # mm -> inches
    frame.insert(0, "city", city)
    return frame


def combine(frames):
    return pd.concat(frames, ignore_index=True)


def clean(daily):
    return daily.drop_duplicates(subset=["city", "date"]).dropna().reset_index(drop=True)


def add_season(daily):
    winter = daily[daily["date"].dt.month.isin(WINTER_MONTHS)].copy()
    year = winter["date"].dt.year
    start = year.where(winter["date"].dt.month == 12, year - 1)
    winter["season"] = start.astype(str) + "-" + (start + 1).astype(str).str[-2:]
    return winter.reset_index(drop=True)


def classify_day(row):
    """What kind of winter day it was."""
    if row["snow_in"] >= SNOW_DAY_INCHES:
        return "Snow day"
    if row["high_f"] < 20:
        return "Bitter cold"
    if row["high_f"] <= 32:
        return "Below freezing"
    return "Above freezing"


def summarise_winters(daily):
    daily = daily.copy()
    daily["day_type"] = daily.apply(classify_day, axis=1)
    return daily.groupby(["city", "season"], as_index=False).agg(
        total_snow_in=("snow_in", "sum"),
        snow_days=("day_type", lambda d: (d == "Snow day").sum()),
        freezing_days=("high_f", lambda h: (h <= 32).sum()),
        avg_high_f=("high_f", "mean"),
        avg_low_f=("low_f", "mean"),
    ).round(1)