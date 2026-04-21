from datetime import datetime, timedelta
import requests
import pandas as pd

def get_hourly_forecast(lat, lon, hours=72):
    """
    Fetches hourly forecast data from Open-Meteo API for the given number of hours (default 72).
    Returns a pandas DataFrame with hourly weather parameters.
    """
    start_date = datetime.today().strftime('%Y-%m-%d')
    end_date = (datetime.today() + timedelta(days=hours // 24)).strftime('%Y-%m-%d')

    url = (
        "https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&start_date={start_date}&end_date={end_date}"
        "&hourly=temperature_2m,relative_humidity_2m,rain,et0_fao_evapotranspiration,"
        "wind_speed_10m,shortwave_radiation,snowfall"
        "&timezone=Europe/Athens"
    )

    response = requests.get(url)
    data = response.json()
    hourly = data.get('hourly', {})

    df = pd.DataFrame({
        'time': hourly.get('time', []),
        'temperature': hourly.get('temperature_2m', []),
        'humidity': hourly.get('relative_humidity_2m', []),
        'rain': hourly.get('rain', []),
        'et0': hourly.get('et0_fao_evapotranspiration', []),
        'wind_speed': hourly.get('wind_speed_10m', []),
        'shortwave_radiation': hourly.get('shortwave_radiation', []),
        'snowfall': hourly.get('snowfall', []),
    })

    df['time'] = pd.to_datetime(df['time'])
    return df

def convert_hourly_to_daily(df_hourly):
    """
    Converts hourly weather data to daily aggregates (max, min, mean, sum).
    Includes temperature, humidity, rain, et0, wind, sunshine, snowfall.
    """
    print('helooooooo')
    df_hourly['date'] = df_hourly['time'].dt.date

    df_daily = df_hourly.groupby('date').agg({
        'temperature': ['max', 'min', 'mean'],
        'humidity': ['max', 'min', 'mean'],
        'rain': 'sum',
        'et0': 'sum',
        'wind_speed': 'max',
        'shortwave_radiation': 'sum',
        'snowfall': 'sum'
    })

    df_daily.columns = [
        'temperature_max', 'temperature_min', 'temperature_avg',
        'humidity_max', 'humidity_min', 'humidity_avg',
        'rainfall', 'et0',
        'wind_speed_max',
        'sunshine_duration',
        'snowfall_sum'
    ]
    df_daily = df_daily.reset_index()

    return df_daily

def get_daily_forecast(lat, lon, days=3):
    """
    Gets daily forecast computed from hourly data.
    """
    df_hourly = get_hourly_forecast(lat, lon, hours=days*24)
    df_daily = convert_hourly_to_daily(df_hourly)
    return df_daily
