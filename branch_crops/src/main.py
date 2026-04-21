# main.py

import logging
from db import get_engine, create_tables
from etl import run_etl

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')

if __name__ == "__main__":
    engine = get_engine()
    create_tables(engine)
    run_etl(engine, "./data/Crop_recommendation(1).csv")
