# config.py

DB_CONFIG = {
    'user': 'myuser',
    'password': 'password',
    'host': 'my_postgres',
    'port': 5432,
    'database': 'mydb'
}

CROP_SEASON_MAP = {
    "grapes": [6, 7, 8, 9],
    "oranges": [11, 12, 1, 2, 3],
    "pomegranate": [9, 10, 11],
    "apples": [9, 10],
    "lentil": [3, 4, 5, 6],
    "cotton": [7, 8, 9, 10],
    "watermelon": [6, 7, 8],
    "muskmelon": [6, 7, 8],
    "banana": list(range(1, 13)),
    "chickpea": [2, 3, 4, 5]
}

COMMONLY_GROWN_IN_GREECE = [
    {
        "crops": ["grapes", "oranges", "pomegranate"],
        "location": "Argolis, Peloponnese",
        "latitude": 37.6167,
        "longitude": 22.8667
    },
    {
        "crops": ["apples", "lentil", "cotton"],
        "location": "Farsala, Thessaly)",
        "latitude": 39.5000,
        "longitude": 22.4000
    },
    {
        "crops": ["watermelon", "muskmelon"],
        "location": "Ilia, Peloponnese",
        "latitude": 37.7000,
        "longitude": 21.4500
    },
    {
        "crops": ["banana"],
        "location": "Ierapetra, Crete",
        "latitude": 35.0117,
        "longitude": 25.7426
    },
    {
        "crops": ["chickpea"],
        "location": "Kozani, Western Macedonia",
        "latitude": 40.3000,
        "longitude": 21.7833
    }
]

locations = {
    "Argolis_Peloponnese": {"lat": 37.6167, "lon": 22.8667},
    "Farsala_Thessaly": {"lat": 39.5000, "lon": 22.4000},
    "Ilia_Western_Greece": {"lat": 37.7000, "lon": 21.4500},
    "Kozani_Western_Macedonia": {"lat": 40.3000, "lon": 21.7833},
}

years = [2020,2021,2022,2023, 2024]

archive_folder = "weather_archive"

daily_params = [
    "temperature_2m_max", "temperature_2m_min", "precipitation_sum",
    "rain_sum", "windspeed_10m_max", "sunshine_duration",
    "uv_index_max", "et0_fao_evapotranspiration", "weathercode"
]

hourly_params = [
    "temperature_2m", "relative_humidity_2m", "dew_point_2m",
    "precipitation", "rain", "showers", "snowfall", "cloudcover",
    "windspeed_10m", "winddirection_10m", "weathercode", "uv_index"
]

daily_cols = ["time", "temperature_2m_max", "temperature_2m_min", "rain_sum", "windspeed_10m_max", "sunshine_duration", "et0_fao_evapotranspiration"]
hourly_cols = ["time", "rain", "snowfall", "temperature_2m", "relative_humidity_2m"]

# Thresholds
WINDY_THRESHOLD = 15        # wind speed in m/s
RAINY_THRESHOLD = 20        # rainfall in mm
HOT_THRESHOLD = 35          # temperature in °C
COLD_THRESHOLD = 0          # temperature in °C
SNOW_THRESHOLD = 5          # snowfall in mm

