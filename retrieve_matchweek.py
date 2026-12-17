import duckdb
from dotenv import load_dotenv
import os
import logging
import json

load_dotenv()
motherduck_token= os.getenv('DBT_ENV_SECRET_MOTHERDUCK_TOKEN')
database='my_db'
schema='development'
data_dir = 'matchweek_data'

league_id = 39
season_year = 2023
matchweek = 11

# logger=logging.getLogger()

con = duckdb.connect(f'md:?motherduck_token={motherduck_token}')


rows = (
                con.execute(f"""select matchweek_payload from {schema}.mart__matchweek where league_id = {league_id} and season_year = {season_year} and matchweek = {matchweek}""").fetchall()
                
            )

if not rows:
    raise ValueError("No matching row found.")

if len(rows) > 1:
    raise ValueError(f"Expected 1 row, got {len(rows)}. Handle multiple rows explicitly.")

payload_obj = json.loads(rows[0][0])

print(payload_obj)

output_path = (f"{data_dir}/matchweek_{league_id}_{season_year}_mw{matchweek}.json")

with open(output_path, "w") as f:
    json.dump(payload_obj, f)
