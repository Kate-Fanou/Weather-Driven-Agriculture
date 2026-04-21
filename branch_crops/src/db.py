# db.py

from sqlalchemy import create_engine, text
from config import DB_CONFIG

def get_engine():
    url = f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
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
            name VARCHAR(100) NOT NULL,
            CONSTRAINT unique_location_name_lat_long UNIQUE (name, lat, long)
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

