# etl.py

import pandas as pd
import logging
from .config import COMMONLY_GROWN_IN_GREECE, CROP_SEASON_MAP
from .db import insert_crops, insert_locations, insert_cultivation_conditions, insert_farmers_crop,insert_farmers,create_views

def prepare_conditions(df_path, all_crops):
    df = pd.read_csv(df_path)
    df = df[df['label'].isin(all_crops)]
    df_grouped = df.groupby('label').agg(
        min_temperature=('temperature', 'min'),
        max_temperature=('temperature', 'max'),
        avg_temperature=('temperature', 'mean'),
        min_humidity=('humidity', 'min'),
        max_humidity=('humidity', 'max'),
        avg_humidity=('humidity', 'mean'),
        min_rainfall=('rainfall', 'min'),
        max_rainfall=('rainfall', 'max'),
        avg_rainfall=('rainfall', 'mean')
    ).reset_index()

    df_grouped['season_months'] = df_grouped['label'].map(CROP_SEASON_MAP)
    return df_grouped

def run_etl(engine, crop_csv_path):
    all_crops = list({crop for loc in COMMONLY_GROWN_IN_GREECE for crop in loc['crops']})
    df_conditions = prepare_conditions(crop_csv_path, all_crops)

    insert_crops(engine, all_crops)
    insert_locations(engine, COMMONLY_GROWN_IN_GREECE)
    insert_cultivation_conditions(engine, df_conditions)
    insert_farmers(engine)
    insert_farmers_crop(engine, COMMONLY_GROWN_IN_GREECE)
    


    logging.info("ETL complete.")
