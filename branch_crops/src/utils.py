import os
import pandas as pd
from datetime import datetime, timedelta
import math
from config import WINDY_THRESHOLD , RAINY_THRESHOLD,HOT_THRESHOLD ,COLD_THRESHOLD ,SNOW_THRESHOLD

def get_day_before_yesterday():
    return (datetime.utcnow() - timedelta(days=2)).strftime("%Y-%m-%d")


def get_last_date_from_csv(filepath):
    if not os.path.exists(filepath):
        return None
    df = pd.read_csv(filepath)
    if df.empty:
        return None
    return df['time'].max()

def safe_value(value):
    return None if value is None or (isinstance(value, float) and math.isnan(value)) else value

def check_alerts_for_crop(t_max_opt, t_min_opt, min_hum_opt, max_hum_opt, rain_min_opt, rain_opt_max, df_daily):
    alerts = []

    for _, row in df_daily.iterrows():
        date = row['date']
        messages = []

        t_max = row.get('temperature_max')
        t_min = row.get('temperature_min')
        rain = row.get('rainfall')
        min_hum = row.get('humidity_min')
        max_hum = row.get('humidity_max')

        # Temperature alerts
        if t_max is not None and t_max > t_max_opt:
            messages.append(
                f"⚠️ High temperature alert: Max temperature {t_max}°C exceeds optimal {t_max_opt}°C. "
                f"Irrigation or shading might be needed to protect crops."
            )

        if t_min is not None and t_min < t_min_opt:
            messages.append(
                f"🌡️ Low temperature alert: Min temperature {t_min}°C is below optimal {t_min_opt}°C. "
                f"Consider crop covers or frost protection if necessary."
            )

        # Humidity alerts
        if min_hum is not None and min_hum < min_hum_opt:
            messages.append(
                f"💧 Low humidity alert: Min humidity {min_hum}% is below optimal {min_hum_opt}%. "
                f"Watch for wilting or water stress signs."
            )

        if max_hum is not None and max_hum > max_hum_opt:
            messages.append(
                f"💦 High humidity alert: Max humidity {max_hum}% exceeds optimal {max_hum_opt}%. "
                f"This may increase the risk of fungal diseases."
            )

        # Rainfall alerts
        if rain is not None and rain < rain_min_opt:
            messages.append(
                f"🌧️ Low rainfall alert: Only {rain} mm expected, below optimal {rain_min_opt} mm. "
                f"Plan for additional irrigation."
            )

        if rain is not None and rain > rain_opt_max:
            messages.append(
                f"🌊 Excess rainfall alert: {rain} mm exceeds optimal {rain_opt_max} mm. "
                f"Ensure good drainage and delay agrochemical applications if needed."
            )

        if messages:
            full_message = f"📅 **Advisory for {date}**\n" + "\n".join(messages)
            alerts.append(full_message)

    return alerts



def check_alerts(df_daily):
    alerts = []

    for _, row in df_daily.iterrows():
        date = row['date']
        messages = []

        t_max = row.get('temperature_max')
        t_min = row.get('temperature_min')
        wind = row.get('wind_speed_max')
        rain = row.get('rainfall')
        snow = row.get('snowfall_sum')

        # Temperature alerts
        if t_max is not None and t_max >= HOT_THRESHOLD:
            messages.append(
                f"High temperature alert: Maximum temperature is expected to reach {t_max}°C. "
                f"Take precautions to reduce heat stress on crops and animals (use shade, ventilation, irrigation)."
            )

        if t_min is not None and t_min <= COLD_THRESHOLD:
            messages.append(
                f"Cold temperature alert: Minimum temperature will drop to {t_min}°C. "
                f"Frost risk — protect sensitive plants and livestock from cold exposure."
            )

        # Wind alert
        if wind is not None and wind >= WINDY_THRESHOLD:
            messages.append(
                f"Strong winds expected: Wind speed may reach {wind} m/s. "
                f"Secure greenhouses, shade nets, and support young or tall crops."
            )

        # Rainfall alert
        if rain is not None and rain >= RAINY_THRESHOLD:
            messages.append(
                f"Heavy rainfall forecast: {rain} mm of rain expected. "
                f"Ensure drainage systems are clear and delay fertilizer or pesticide applications if possible."
            )

        # Snowfall alert
        if snow is not None and snow >= SNOW_THRESHOLD:
            messages.append(
                f"Snowfall warning: {snow} mm of snow expected. "
                f"Protect livestock and structures from cold and snow load. Monitor for crop damage."
            )

        if messages:
            full_message = f"📅 **Advisory for {date}**\n" + "\n".join(messages)
            alerts.append(full_message)

    return alerts
