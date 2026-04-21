import logging
from datetime import datetime, timedelta

from config import locations, years
from db import get_engine, create_tables_historical
from historical_data_fetcher import fetch_and_save
from utils import get_day_before_yesterday
from insert import get_last_year,get_last_date
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def run_elt_pipeline():
    logging.info("Starting ELT pipeline...")

    #Get DB engine and create tables if needed
    engine = get_engine()
    create_tables_historical(engine)
    logging.info("Database tables ensured.")

    # Fetch and insert historical weather data
    for loc_label, coords in locations.items():
        lat=coords["lat"],
        lon=coords["lon"]
        result_date=get_last_date(engine,lat,lon)
        if result_date is None:
            result_date="2025-01-01"
            result_date = datetime.strptime(result_date, "%Y-%m-%d").date()
        logging.info(result_date)
        result_year=get_last_year(engine,lat,lon)
        if result_year is None:
            result_year=0
        logging.info(result_year)

        for year in years:
            if year>result_year:
                logging.info(f"Fetching full-year data for {loc_label} in {year}")
                fetch_and_save(
                    lat=coords["lat"],
                    lon=coords["lon"],
                    start_date=f"{year}-01-01",
                    end_date=f"{year}-12-31",
                    year=year
                )

    #Incremental load for the current year (only for 2025)
    current_year = datetime.utcnow().year
    if current_year == 2025:
        yesterday = get_day_before_yesterday()
        for loc_label, coords in locations.items():
            start_date = "2025-01-01"
            if result_date and result_date.strftime("%Y-%m-%d") > start_date:
                start_date = result_date.strftime("%Y-%m-%d")
            end_date = yesterday

            if start_date <= end_date:
                logging.info(f"Incrementally fetching data for {loc_label} from {start_date} to {end_date}")
                fetch_and_save(
                    lat=coords["lat"],
                    lon=coords["lon"],
                    start_date=start_date,
                    end_date=end_date,
                    year=2025
                )
            else:
                logging.info(f"No new data needed for {loc_label}")

    logging.info("ELT pipeline completed.")


if __name__ == "__main__":
    run_elt_pipeline()
