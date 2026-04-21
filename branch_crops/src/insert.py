from sqlalchemy import text
import logging
import math
from utils import safe_value

def insert_crops(engine, crops):
    query = """
    INSERT INTO crop (name_crop)
    VALUES (:name_crop)
    ON CONFLICT ON CONSTRAINT unique_crop_name DO NOTHING;
    """
    with engine.begin() as conn:
        for name in crops:
            conn.execute(text(query), {"name_crop": name})
    logging.info("Inserted crop data.")

def insert_locations(engine, locations):
    query = """
    INSERT INTO location (name, lat, long)
    VALUES (:location, :latitude, :longitude)
    ON CONFLICT ON CONSTRAINT unique_location_name_lat_long DO NOTHING;
    """
    with engine.begin() as conn:
        for loc in locations:
            conn.execute(text(query), {
                "location": loc['location'],
                "latitude": loc['latitude'],
                "longitude": loc['longitude']
            })

def insert_cultivation_conditions(engine, df):
    with engine.begin() as conn:
        for _, row in df.iterrows():
            crop_name = row['label']
            season = row['season_months']
            sql = text(f"""
                INSERT INTO cultivation_conditions (
                    id_crop,
                    min_temperature, max_temperature, avg_temperature,
                    min_humidity, max_humidity, avg_humidity,
                    min_rainfall, max_rainfall, avg_rainfall,
                    season
                ) VALUES (
                    (SELECT id_crop FROM crop WHERE name_crop = :crop),
                    :min_temp, :max_temp, :avg_temp,
                    :min_hum, :max_hum, :avg_hum,
                    :min_rain, :max_rain, :avg_rain,
                    :season
                )
                ON CONFLICT ON CONSTRAINT unique_crop_id DO NOTHING;
            """)
            conn.execute(sql, {
                "crop": crop_name,
                "min_temp": row['min_temperature'],
                "max_temp": row['max_temperature'],
                "avg_temp": row['avg_temperature'],
                "min_hum": row['min_humidity'],
                "max_hum": row['max_humidity'],
                "avg_hum": row['avg_humidity'],
                "min_rain": row['min_rainfall'],
                "max_rain": row['max_rainfall'],
                "avg_rain": row['avg_rainfall'],
                "season": season
            })
def insert_farmers(engine):
    with engine.begin() as conn:
        for i in range(1, 11):
            name = f"FarmerName{i}"
            surname = f"Surname{i}"
            email = "margipsi96@gmail.com"  # same email for all

            conn.execute(text("""
                INSERT INTO farmer (name, surname, email)
                VALUES (:name, :surname, :email);
            """), {
                "name": name,
                "surname": surname,
                "email": email
            })

from sqlalchemy import text

def insert_farmers_crop(engine, locations):
    counter = 1  # used if you are assigning new fake farmer IDs
    with engine.begin() as conn:
        for entry in locations:
            lat, lon = entry['latitude'], entry['longitude']

            # Get location ID
            location_id = conn.execute(text(
                "SELECT location_id FROM location WHERE lat = :lat AND long = :lon"
            ), {"lat": lat, "lon": lon}).scalar_one_or_none()

            if not location_id:
                continue

            for crop in entry['crops']:
                # Get crop ID
                crop_id = conn.execute(text(
                    "SELECT id_crop FROM crop WHERE name_crop = :name"
                ), {"name": crop}).scalar_one_or_none()

                if crop_id:
                    conn.execute(text("""
                        INSERT INTO farmers_crop (id_farmer, crop_id, location_id)
                        VALUES (:farmer_id, :crop_id, :location_id)
                        ON CONFLICT DO NOTHING;
                    """), {
                        "farmer_id": counter,
                        "crop_id": crop_id,
                        "location_id": location_id
                    })
                    counter += 1


def insert_hourly_weather(engine, **kwargs):
    timestamp = kwargs.pop("timestamp")
    latitude = kwargs.pop("latitude")
    longitude = kwargs.pop("longitude")

    # Sanitize inputs using safe_value
    data = {
        "timestamp": timestamp,
        "latitude": latitude,
        "longitude": longitude,
        "temperature_2m": safe_value(kwargs.pop("temperature_2m")),
        "relative_humidity_2m": safe_value(kwargs.pop("relative_humidity_2m")),
        "dew_point_2m": safe_value(kwargs.pop("dew_point_2m")),
        "precipitation": safe_value(kwargs.pop("precipitation")),
        "rain": safe_value(kwargs.pop("rain")),
        "showers": safe_value(kwargs.pop("showers")),
        "snowfall": safe_value(kwargs.pop("snowfall")),
        "cloudcover": safe_value(kwargs.pop("cloudcover")),
        "windspeed_10m": safe_value(kwargs.pop("windspeed_10m")),
        "winddirection_10m": safe_value(kwargs.pop("winddirection_10m")),
        "weathercode": safe_value(kwargs.pop("weathercode")),
        "uv_index": safe_value(kwargs.pop("uv_index")),
    }

    with engine.begin() as conn:
        location_id = conn.execute(text("""
            SELECT location_id FROM location WHERE lat = :lat AND long = :long
        """), {"lat": latitude, "long": longitude}).scalar_one_or_none()

        if location_id is None:
            raise ValueError(f"Location not found for lat={latitude}, long={longitude}")

        conn.execute(text("""
            INSERT INTO hourly_weather (
                timestamp, location_id,
                temperature_2m, relative_humidity_2m, dew_point_2m,
                precipitation, rain, showers, snowfall, cloudcover,
                windspeed_10m, winddirection_10m, weathercode, uv_index
            ) VALUES (
                :timestamp, :location_id,
                :temperature_2m, :relative_humidity_2m, :dew_point_2m,
                :precipitation, :rain, :showers, :snowfall, :cloudcover,
                :windspeed_10m, :winddirection_10m, :weathercode, :uv_index
            )
            ON CONFLICT (timestamp, location_id) DO NOTHING;
        """), {
            **data,
            "location_id": location_id,
        })


def insert_daily_weather(engine, **kwargs):
    date = kwargs.pop("date")
    latitude = kwargs.pop("latitude")
    longitude = kwargs.pop("longitude")

    data = {
        "date": date,
        "latitude": latitude,
        "longitude": longitude,
        "temperature_2m_max": safe_value(kwargs.pop("temperature_2m_max")),
        "temperature_2m_min": safe_value(kwargs.pop("temperature_2m_min")),
        "precipitation_sum": safe_value(kwargs.pop("precipitation_sum")),
        "rain_sum": safe_value(kwargs.pop("rain_sum")),
        "windspeed_10m_max": safe_value(kwargs.pop("windspeed_10m_max")),
        "sunshine_duration": safe_value(kwargs.pop("sunshine_duration")),
        "uv_index_max": safe_value(kwargs.pop("uv_index_max")),
        "et0_fao_evapotranspiration": safe_value(kwargs.pop("et0_fao_evapotranspiration")),
        "weathercode": safe_value(kwargs.pop("weathercode")),
    }

    with engine.begin() as conn:
        location_id = conn.execute(text("""
            SELECT location_id FROM location WHERE lat = :lat AND long = :long
        """), {"lat": latitude, "long": longitude}).scalar_one_or_none()

        if location_id is None:
            raise ValueError(f"Location not found for lat={latitude}, long={longitude}")

        conn.execute(text("""
            INSERT INTO daily_weather (
                date, location_id,
                temperature_2m_max, temperature_2m_min,
                precipitation_sum, rain_sum,
                windspeed_10m_max, sunshine_duration,
                uv_index_max, et0_fao_evapotranspiration, weathercode
            ) VALUES (
                :date, :location_id,
                :temperature_2m_max, :temperature_2m_min,
                :precipitation_sum, :rain_sum,
                :windspeed_10m_max, :sunshine_duration,
                :uv_index_max, :et0_fao_evapotranspiration, :weathercode
            )
            ON CONFLICT (date, location_id) DO NOTHING;
        """), {
            **data,
            "location_id": location_id,
        })

def get_last_date(engine,lat,lon):
    with engine.begin() as conn:
        result = conn.execute(text("""
                    SELECT MAX(dw.date) 
                    FROM daily_weather dw
                    JOIN location l ON dw.location_id = l.location_id
                    WHERE l.lat = :lat AND l.long = :lon
                """), {"lat": lat, "lon": lon}).scalar_one()
    return result

def get_last_year(engine,lat,lon):
    with engine.begin() as conn:
        result = conn.execute(text("""
                        SELECT MAX(EXTRACT(YEAR FROM dw.date)) AS last_year
                        FROM daily_weather dw
                        JOIN location l ON dw.location_id = l.location_id
                        WHERE l.lat = :lat AND l.long = :lon
                    """), {"lat": lat, "lon": lon}).scalar_one()
    return result

def get_farmers_locations(engine):
    query = """
        SELECT DISTINCT
            l.location_id,
            l.name,
            l.lat,
            l.long
        FROM farmers_crop fc
        JOIN location l ON fc.location_id = l.location_id;
    """
    with engine.connect() as conn:
        result = conn.execute(text(query))
        return result.fetchall()
    
def get_farmers_crops(engine):
    query = """
        SELECT
            f.id AS farmer_id,
            f.name AS farmer_name,
            f.surname AS farmer_surname,
            f.email AS farmer_email,
            c.name_crop,
            cc.min_temperature,
            cc.max_temperature,
            avg_temperature,
            cc.min_humidity,
            cc.max_humidity,
            cc.avg_humidity,
            cc.min_rainfall,
            cc.max_rainfall,
            cc.avg_rainfall,
            fc.location_id,
            l.lat,
            l.long
        FROM farmers_crop fc
        JOIN farmer f ON fc.id_farmer = f.id
        JOIN crop c ON fc.crop_id = c.id_crop
        JOIN cultivation_conditions cc ON cc.id_crop = c.id_crop
        JOIN location l ON fc.location_id=l.location_id;
    """
    with engine.connect() as conn:
        result = conn.execute(text(query))
        return result.fetchall()
    
    