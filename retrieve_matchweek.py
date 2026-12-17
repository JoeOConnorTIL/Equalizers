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

def retrieve_matchweek(
    league_id: int = 39,
    season_year: int = 2023,
    matchweek: int = 11,
    data_dir: str = "matchweek_data",
) -> bool:
    

    logger=logging.getLogger()

    con = duckdb.connect(f'md:?motherduck_token={motherduck_token}')


    rows = (
                    con.execute(f"""select matchweek_payload from {schema}.mart__matchweek where league_id = {league_id} and season_year = {season_year} and matchweek = {matchweek}""").fetchall()
                    
                )

    if not rows:
                    logger.error(
                        "No matchweek row found for league %s, season %s, matchweek %s.",
                        league_id,
                        season_year,
                        matchweek,
                    )
                    return False

    if len(rows) > 1:
                    logger.error(
                        "Expected one matchweek row for league %s, season %s, matchweek %s; got %s.",
                        league_id,
                        season_year,
                        matchweek,
                        len(rows),
                    )
                    return False

    payload_obj = json.loads(rows[0][0])

    print(payload_obj)

    output_path = (f"{data_dir}/matchweek_{league_id}_{season_year}_mw{matchweek}.json")

    with open(output_path, "w") as f:
        json.dump(payload_obj, f)

    logger.info("Saved matchweek data to %s", output_path)
    return True
