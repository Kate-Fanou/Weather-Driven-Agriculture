import logging
from .db import create_views,get_engine
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
def main_view():
    
    engine = get_engine()
    create_views(engine)
    