import os
import pandas as pd
from datetime import datetime, timedelta
import math
from .config import WINDY_THRESHOLD , RAINY_THRESHOLD,HOT_THRESHOLD ,COLD_THRESHOLD ,SNOW_THRESHOLD

import smtplib
from email.message import EmailMessage

def send_email_alerts(alerts, subject, sender_email, sender_password, recipient_email, smtp_server='smtp.gmail.com', smtp_port=587):
    # Combine all alert messages into one body
    body = "\n\n".join(alerts)

    # Construct the email
    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = recipient_email

    # Send the email using SMTP
    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()  # Secure the connection
            server.login(sender_email, sender_password)
            server.send_message(msg)
            print("Email sent successfully.")
    except Exception as e:
        print("Failed to send email:", e)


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

def check_alerts_combined(df_daily,
                          t_max_opt=None, t_min_opt=None,
                          min_hum_opt=None, max_hum_opt=None,
                          rain_min_opt=None, rain_opt_max=None,
                          thresholds=None):
    """
    Combines general weather alerts with crop-specific optimal threshold checks,
    separating their advisories in the message output (no emojis).
    """

    alerts = []


    for _, row in df_daily.iterrows():
        date = row['date']
        general_messages = []
        crop_messages = []

        # Extract weather data
        t_max = row.get('temperature_max')
        t_min = row.get('temperature_min')
        min_hum = row.get('humidity_min')/30
        max_hum = row.get('humidity_max')/30
        wind = row.get('wind_speed_max')
        rain = row.get('rainfall')
        snow = row.get('snowfall_sum')

        # --- General weather alerts ---
        if t_max is not None and t_max >= HOT_THRESHOLD:
            general_messages.append(
                f"High temperature alert: Maximum temperature will reach {t_max}°C. "
                f"Protect crops and animals from heat stress."
            )
        if t_min is not None and t_min <= COLD_THRESHOLD:
            general_messages.append(
                f"Cold temperature alert: Minimum temperature will drop to {t_min}°C. "
                f"Frost risk — protect sensitive plants and livestock."
            )
        if wind is not None and wind >= WINDY_THRESHOLD:
            general_messages.append(
                f"Strong wind alert: Wind speed may reach {wind} m/s. "
                f"Secure infrastructure and support vulnerable crops."
            )
        if rain is not None and rain >= RAINY_THRESHOLD:
            general_messages.append(
                f"Heavy rainfall alert: {rain} mm expected. "
                f"Ensure drainage systems are clear and delay spraying if possible."
            )
        if snow is not None and snow >= SNOW_THRESHOLD:
            general_messages.append(
                f"Snowfall warning: {snow} mm expected. "
                f"Protect livestock and monitor for snow damage."
            )
        # --- Crop-specific optimal range checks ---
        if t_max_opt is not None and t_max is not None and t_max > t_max_opt:
            crop_messages.append(
                f"High temperature for crops: Max temperature {t_max}°C exceeds optimal {t_max_opt}°C. "
                f"Irrigation or shading may be needed."
            )
        if t_min_opt is not None and t_min is not None and t_min < t_min_opt:
            crop_messages.append(
                f"Low temperature for crops: Min temperature {t_min}°C is below optimal {t_min_opt}°C. "
                f"Use covers or frost protection."
            )
        if min_hum_opt is not None and min_hum is not None and min_hum < min_hum_opt:
            crop_messages.append(
                f"Low humidity for crops: Min humidity {min_hum}% is below optimal {min_hum_opt}%. "
                f"Monitor for water stress."
            )
        if max_hum_opt is not None and max_hum is not None and max_hum > max_hum_opt:
            crop_messages.append(
                f"High humidity for crops: Max humidity {max_hum}% exceeds optimal {max_hum_opt}%. "
                f"Risk of fungal diseases may increase."
            )
        if rain_min_opt is not None and rain is not None and rain < rain_min_opt:
            crop_messages.append(
                f"Low rainfall for crops: Only {rain} mm expected, below optimal {rain_min_opt} mm. "
                f"Plan for additional irrigation."
            )
        if rain_opt_max is not None and rain is not None and rain > rain_opt_max:
            crop_messages.append(
                f"Excess rainfall for crops: {rain} mm exceeds optimal {rain_opt_max} mm. "
                f"Ensure good drainage and delay agrochemical applications if needed."
            )
        # Compile alert message
        if general_messages or crop_messages:
            full_message = f"Advisory for {date}\n"

            if general_messages:
                full_message += "\nGeneral Weather Alerts:\n" + "\n".join(general_messages)

            if crop_messages:
                full_message += "\n\nCrop-Specific Recommendations:\n" + "\n".join(crop_messages)

            alerts.append(full_message)

    return alerts
