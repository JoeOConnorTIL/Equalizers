from upload_to_db import upload_to_db
import duckdb
from dotenv import load_dotenv
import os
from pathlib import Path
from logging import getLogger

logger =getLogger()
load_dotenv()
motherduck_token= os.getenv('DBT_ENV_SECRET_MOTHERDUCK_TOKEN')

upload_to_db("./generated", 'my_db', 'development')