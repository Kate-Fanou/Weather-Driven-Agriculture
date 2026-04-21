from sqlalchemy import create_engine, text
import pandas as pd
from .db import get_engine,get_farmers_crops
from .forecast import get_daily_forecast  # make sure these are updated imports
from .utils import check_alerts_combined,send_email_alerts

def main():
    engine = get_engine()
    farmer_alerts = []

    farmers_info = get_farmers_crops(engine)

    for farmer in farmers_info:
        (
            farmer_id, name, surname, email, crop,
            t_min_opt, t_max_opt, t_avg_opt,
            h_min_opt, h_max_opt, h_avg_opt,
            r_min_opt, r_max_opt, r_avg_opt,
            location_id,lat,lon
        ) = farmer

        try:
            # Reuse forecast if already fetched
            df_daily = get_daily_forecast(lat, lon, days=3)
            print('here')

            # Crop-specific alerts
            crop_alerts = check_alerts_combined(
                t_max_opt=t_max_opt,
                t_min_opt=t_min_opt,
                min_hum_opt=h_min_opt,
                max_hum_opt=h_max_opt,
                rain_min_opt=r_min_opt,
                rain_opt_max=r_max_opt,
                df_daily=df_daily
            )
            print('here I am ')
            print(crop_alerts)

            if crop_alerts:
                farmer_alerts.append((name, surname, email, crop, crop_alerts))
                print('!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!')
                print(f"\n👨‍🌾 Alerts for {name} {surname} ({email}) - Crop: {crop}")
                #for alert in crop_alerts:
                    #print(alert)
                print('ehere')
                send_email_alerts(
                    alerts=crop_alerts,
                    subject="Daily Weather & Crop Advisory",
                    sender_email="margipsi96@gmail.com",
                    sender_password="wydd msev nqkj ozcf",
                    recipient_email="margipsi96@gmail.com"
                )
                
            else:
                print('##########################################')
                print(f"\n✅ No specific alerts for {name} {surname}.")

        except Exception as e:
            print(f"❌ Error generating alerts for farmer {name} {surname}: {e}")

