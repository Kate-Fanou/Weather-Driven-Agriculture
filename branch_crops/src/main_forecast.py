from sqlalchemy import create_engine, text
import pandas as pd
from db import get_engine
from forecast import get_daily_forecast  # make sure these are updated imports
from insert import get_farmers_locations
from utils import check_alerts,check_alerts_for_crop

def main():
    engine = get_engine()
    locations = get_farmers_locations(engine)
    general_alerts={}

    for loc in locations:
        location_id, name, lat, lon = loc
    
        try:

            # Calculate daily from hourly (e.g., mean humidity, etc.)
            df_daily= get_daily_forecast(lat,lon,3)


            # Alerts
            alerts = check_alerts(df_daily)
            if alerts:
                print("⚠️ Weather Alerts:")
                for issues in alerts:
                    print(issues)
                    
                general_alerts[location_id]=alerts
            else:
                print("✅ No alerts for this period.")
                general_alerts[location_id]=['No alerts for this period.']

        except Exception as e:
            print(f"❌ Error fetching weather for {name}: {e}")
    from insert import get_farmers_crops  # Assumes this function returns farmer + crop + location info

    print("\n📢 Generating personalized alerts for farmers...\n")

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

            # Crop-specific alerts
            crop_alerts = check_alerts_for_crop(
                t_max_opt=t_max_opt,
                t_min_opt=t_min_opt,
                min_hum_opt=h_min_opt,
                max_hum_opt=h_max_opt,
                rain_min_opt=r_min_opt,
                rain_opt_max=r_max_opt,
                df_daily=df_daily
            )

            # Combine with general weather alerts
            general = general_alerts.get(location_id, [])
            all_alerts = general + crop_alerts

            if all_alerts:
                farmer_alerts.append((name, surname, email, crop, all_alerts))
                print(f"\n👨‍🌾 Alerts for {name} {surname} ({email}) - Crop: {crop}")
                for alert in all_alerts:
                    print(alert)
            else:
                print(f"\n✅ No specific alerts for {name} {surname}.")

        except Exception as e:
            print(f"❌ Error generating alerts for farmer {name} {surname}: {e}")

   

if __name__ == "__main__":
    main()
