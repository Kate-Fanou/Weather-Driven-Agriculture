# main.py

import logging
from .db import get_engine, create_tables
from .etl import run_etl
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))  # this is 'scripts/src'
    # Move one directory up to 'scripts'
    data_dir = os.path.abspath(os.path.join(base_dir, '..', 'data'))
    csv_path = os.path.join(data_dir, 'Crop_recommendation.csv')
    
    engine = get_engine()
    create_tables(engine)
    run_etl(engine, csv_path)
