# db.py

from sqlalchemy import create_engine, text
from .config import DB_CONFIG

from airflow.hooks.base import BaseHook
from sqlalchemy import create_engine

import logging
import math
from .utils import safe_value

def get_engine():
    conn = BaseHook.get_connection("my_postgres_con")  # Replace with your actual conn_id from Airflow UI
    url = f"postgresql+psycopg2://{conn.login}:{conn.password}@{conn.host}:{conn.port}/{conn.schema}"
    return create_engine(url)

def create_tables(engine):
    create_queries = [
        """
        CREATE TABLE IF NOT EXISTS crop (
            id_crop SERIAL PRIMARY KEY,
            name_crop VARCHAR(100) NOT NULL,
            CONSTRAINT unique_crop_name UNIQUE (name_crop)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS cultivation_conditions (
            id SERIAL PRIMARY KEY,
            id_crop INTEGER,
            min_temperature FLOAT,
            max_temperature FLOAT,
            avg_temperature FLOAT,
            min_humidity FLOAT,
            max_humidity FLOAT,
            avg_humidity FLOAT,
            min_rainfall FLOAT,
            max_rainfall FLOAT,
            avg_rainfall FLOAT,
            season INTEGER[],
            FOREIGN KEY (id_crop) REFERENCES crop(id_crop) ON DELETE RESTRICT,
            CONSTRAINT unique_crop_id UNIQUE (id_crop)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS location (
            location_id SERIAL PRIMARY KEY,
            lat FLOAT,
            long FLOAT,
            location_formatted VARCHAR(100) NOT NULL,
            CONSTRAINT unique_location_name_lat_long UNIQUE (location_formatted, lat, long)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS farmer (
        id SERIAL PRIMARY KEY,
        name TEXT NOT NULL,
        surname TEXT NOT NULL,
        email TEXT  NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS farmers_crop (
        id_farmer INTEGER,
        crop_id INTEGER,
        location_id INTEGER,
        PRIMARY KEY (id_farmer, crop_id, location_id),
        FOREIGN KEY (id_farmer) REFERENCES farmer(id) ON DELETE RESTRICT,
        FOREIGN KEY (crop_id) REFERENCES crop(id_crop) ON DELETE RESTRICT,
        FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE RESTRICT
        );
        """
    ]
    with engine.begin() as conn:
        for query in create_queries:
            conn.execute(text(query))

def create_tables_historical(engine):
    create_queries = [
        """
        CREATE TABLE IF NOT EXISTS daily_weather (
            date DATE NOT NULL,
            location_id INTEGER NOT NULL,
            temperature_2m_max FLOAT,
            temperature_2m_min FLOAT,
            precipitation_sum FLOAT,
            rain_sum FLOAT,
            windspeed_10m_max FLOAT,
            sunshine_duration FLOAT,
            uv_index_max FLOAT,
            et0_fao_evapotranspiration FLOAT,
            weathercode INTEGER,
            PRIMARY KEY (date, location_id),
            FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE CASCADE
        );
    """,
    """
        CREATE TABLE IF NOT EXISTS hourly_weather (
            timestamp TIMESTAMP NOT NULL,
            location_id INTEGER NOT NULL,
            temperature_2m FLOAT,
            relative_humidity_2m FLOAT,
            dew_point_2m FLOAT,
            precipitation FLOAT,
            rain FLOAT,
            showers FLOAT,
            snowfall FLOAT,
            cloudcover FLOAT,
            windspeed_10m FLOAT,
            winddirection_10m FLOAT,
            weathercode INTEGER,
            uv_index FLOAT,
            PRIMARY KEY (timestamp, location_id),
            FOREIGN KEY (location_id) REFERENCES location(location_id) ON DELETE CASCADE
        );
    """
    ]
    with engine.begin() as conn:
        for query in create_queries:
            conn.execute(text(query))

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
    INSERT INTO location (location_formatted, lat, long)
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
        # Check how many farmers already exist
        result = conn.execute(text("SELECT COUNT(*) FROM farmer"))
        count = result.scalar()

        # Only insert if fewer than 10 exist
        if count < 10:
            for i in range(count + 1, 11):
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
    



def create_views(engine):
    view_queries = [
        # MATERIALIZED VIEW
        """
        CREATE MATERIALIZED VIEW IF NOT EXISTS mv_hourly_weather_monthly AS
        SELECT 
            location_id,
            EXTRACT(YEAR from "timestamp") AS "year",
            TO_CHAR("timestamp", 'MM') AS "month",
            AVG(temperature_2m) AS avg_temperature,
            SUM(snowfall) AS total_snowfall,
            MIN(temperature_2m) AS min_temperature,
            MAX(temperature_2m) AS max_temperature
        FROM hourly_weather
        GROUP BY location_id, "year", "month";
        """,

        # VIEW: location_filtered
        """
        CREATE OR REPLACE VIEW location_filtered AS
        SELECT DISTINCT location_formatted
        FROM location
        WHERE location_formatted NOT IN ('Ierapetra, Crete')
        ORDER BY location_formatted;
        """,

        # VIEW: name_crops
        """
        CREATE OR REPLACE VIEW name_crops AS
        SELECT DISTINCT name_crop
        FROM crop 
        WHERE name_crop NOT IN ('banana','apples')
        ORDER BY name_crop;
        """,

        # VIEW: daily_humidity
        """
        CREATE OR REPLACE VIEW daily_humidity AS 
        SELECT 
            location_id,
            EXTRACT(YEAR from "timestamp") AS "year",
            EXTRACT(MONTH from "timestamp") AS "month",
            DATE("timestamp") as "date",
            AVG(relative_humidity_2m) as "avg_humidity",
            MIN(relative_humidity_2m) as "min_humidity",
            MAX(relative_humidity_2m) as "max_humidity"
        FROM hourly_weather
        GROUP BY DATE("timestamp"), EXTRACT(YEAR from "timestamp"), EXTRACT(MONTH from "timestamp"), location_id;
        """,

        # VIEW: temp_crop_alerts
        """
        CREATE OR REPLACE VIEW temp_crop_alerts AS
        SELECT 
            dw.date,
            dw.temperature_2m_max AS max_temp,
            dw.temperature_2m_min AS min_temp,
            cc.max_temperature AS crop_max_temp,
            cc.min_temperature AS crop_min_temp,
            mhwm.year,
            mhwm.month,
            nc.name_crop,
            lf.location_formatted
        FROM mv_hourly_weather_monthly mhwm
        JOIN daily_weather dw 
            ON dw.location_id = mhwm.location_id
           AND TO_CHAR(dw.date, 'YYYY') = mhwm.year::text
           AND TO_CHAR(dw.date, 'MM') = LPAD(mhwm.month::text, 2, '0')
        JOIN location l 
            ON l.location_id = dw.location_id
        JOIN location_filtered lf 
            ON lf.location_formatted = l.location_formatted
        JOIN farmers_crop fc 
            ON fc.location_id = l.location_id
        JOIN cultivation_conditions cc 
            ON cc.id_crop = fc.crop_id
        JOIN crop c 
            ON c.id_crop = cc.id_crop
        JOIN name_crops nc 
            ON nc.name_crop = c.name_crop;
        """,

        # VIEW: rain_crop_alerts
        """
        CREATE OR REPLACE VIEW rain_crop_alerts AS
        SELECT 
            dw.date,
            dw.rain_sum as rain_sum,
            cc.max_rainfall / 30.0 AS crop_max_rain,
            cc.min_rainfall / 30.0 AS crop_min_rain,
            nc.name_crop,
            lf.location_formatted,
            mhwm.year,
            mhwm.month
        FROM mv_hourly_weather_monthly mhwm
        JOIN daily_weather dw 
            ON dw.location_id = mhwm.location_id
           AND TO_CHAR(dw.date, 'YYYY') = mhwm.year::text
           AND TO_CHAR(dw.date, 'MM') = LPAD(mhwm.month::text, 2, '0')
        JOIN location l 
            ON l.location_id = dw.location_id
        JOIN location_filtered lf 
            ON lf.location_formatted = l.location_formatted
        JOIN farmers_crop fc 
            ON fc.location_id = l.location_id
        JOIN cultivation_conditions cc 
            ON cc.id_crop = fc.crop_id
        JOIN crop c 
            ON c.id_crop = cc.id_crop
        JOIN name_crops nc 
            ON nc.name_crop = c.name_crop;
        """,

        # VIEW: hum_crop_alerts
        """
        CREATE OR REPLACE VIEW hum_crop_alerts AS 
        SELECT
            dh.date,
            dh.min_humidity as min_hum,
            dh.max_humidity as max_hum,
            dh.avg_humidity as avg_hum,
            nc.name_crop,
            lf.location_formatted,
            mhwm.year,
            mhwm.month,
            cc.max_humidity as crop_max_hum,
            cc.min_humidity as crop_min_hum
        FROM mv_hourly_weather_monthly mhwm
        JOIN daily_humidity dh
            ON dh.location_id = mhwm.location_id
           AND TO_CHAR(dh.date, 'YYYY') = mhwm.year::text
           AND TO_CHAR(dh.date, 'MM') = LPAD(mhwm.month::text, 2, '0')
        JOIN location l 
            ON l.location_id = dh.location_id
        JOIN location_filtered lf 
            ON lf.location_formatted = l.location_formatted
        JOIN farmers_crop fc 
            ON fc.location_id = l.location_id
        JOIN cultivation_conditions cc 
            ON cc.id_crop = fc.crop_id
        JOIN crop c 
            ON c.id_crop = cc.id_crop
        JOIN name_crops nc 
            ON nc.name_crop = c.name_crop;
        """
    ]

    with engine.begin() as conn:
        for query in view_queries:
            conn.execute(text(query))

def refresh_mv_hourly_weather_monthly(engine):
    with engine.begin() as conn:
        conn.execute(text("REFRESH MATERIALIZED VIEW mv_hourly_weather_monthly;"))
    
   