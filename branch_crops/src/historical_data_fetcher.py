import os
import requests
import pandas as pd
import logging
from config import archive_folder, daily_params, hourly_params
from db import get_engine
from insert import insert_daily_weather, insert_hourly_weather

# Ensure archive folder exists (can be removed if unused)
os.makedirs(archive_folder, exist_ok=True)

engine = get_engine()

def fetch_and_save( lat, lon, start_date, end_date, year):
    url = (
        f"https://archive-api.open-meteo.com/v1/archive?"
        f"latitude={lat}&longitude={lon}"
        f"&start_date={start_date}&end_date={end_date}"
        f"&daily={','.join(daily_params)}"
        f"&hourly={','.join(hourly_params)}"
        f"&timezone=Europe%2FAthens"
    )

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
    except requests.RequestException as e:
        logging.error(f"Request failed for {lat} {lon} {year}: {e}")
        return

    data = response.json()

    # Insert Daily Data
    if "daily" in data:
        daily_df = pd.DataFrame(data["daily"])
        daily_df["latitude"] = lat
        daily_df["longitude"] = lon

        for _, row in daily_df.iterrows():
            try:
                insert_daily_weather(
                    engine,
                    date=row["time"],
                    latitude=row["latitude"],
                    longitude=row["longitude"],
                    temperature_2m_max=row.get("temperature_2m_max"),
                    temperature_2m_min=row.get("temperature_2m_min"),
                    precipitation_sum=row.get("precipitation_sum"),
                    rain_sum=row.get("rain_sum"),
                    windspeed_10m_max=row.get("windspeed_10m_max"),
                    sunshine_duration=row.get("sunshine_duration"),
                    uv_index_max=row.get("uv_index_max"),
                    et0_fao_evapotranspiration=row.get("et0_fao_evapotranspiration"),
                    weathercode=row.get("weathercode"),
                )
            except Exception as e:
                logging.error(f"DB insert (daily) failed for {lat} {lon} on {row['time']}: {e}")

    # Insert Hourly Data
    if "hourly" in data:
        hourly_df = pd.DataFrame(data["hourly"])
        hourly_df["latitude"] = lat
        hourly_df["longitude"] = lon

        for _, row in hourly_df.iterrows():
            try:
                insert_hourly_weather(
                    engine,
                    timestamp=row["time"],
                    latitude=row["latitude"],
                    longitude=row["longitude"],
                    temperature_2m=row.get("temperature_2m"),
                    relative_humidity_2m=row.get("relative_humidity_2m"),
                    dew_point_2m=row.get("dew_point_2m"),
                    precipitation=row.get("precipitation"),
                    rain=row.get("rain"),
                    showers=row.get("showers"),
                    snowfall=row.get("snowfall"),
                    cloudcover=row.get("cloudcover"),
                    windspeed_10m=row.get("windspeed_10m"),
                    winddirection_10m=row.get("winddirection_10m"),
                    weathercode=row.get("weathercode"),
                    uv_index=row.get("uv_index"),
                )
            except Exception as e:
                logging.error(f"DB insert (hourly) failed for {lat} {lon} at {row['time']}: {e}")
