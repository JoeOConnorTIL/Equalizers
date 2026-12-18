import duckdb
from dotenv import load_dotenv
import os
from modules.game_ids_already_loaded import game_ids_already_loaded
import logging
from datetime import datetime, timedelta, timezone
from modules.logger import initiate_log
import requests
from modules.matches_completed import matches_completed
from modules.fetch_new_fixtures import extract_new_fixtures
from modules.fetch_new_statistics import extract_new_statistics
from modules.fetch_standings import extract_standings
from upload_to_db import upload_to_db
from modules.question_pipeline import (
	build_questions_mart,
	remove_matchweek_payload,
	run_question_generation,
)

# Setting variables
load_dotenv()
motherduck_token= os.getenv('DBT_ENV_SECRET_MOTHERDUCK_TOKEN')
FOOTBALL_API_KEY=os.getenv('FOOTBALL_API_KEY')
base_url = "https://v3.football.api-sports.io/"
endpoint= "fixtures"
league_id= '39'
season = '2023'
matchweek = 13
status = 'FT'
database='my_db'
schema='development'
endpoint='fixtures'
table_name='fixtures'
log_dir='ingestion_logs'
timestamp = datetime.now().strftime('%Y-%m-%d %H-%M-%S') # gives the date/time now

# Initiating logger
logger = initiate_log(timestamp, log_dir, 'equalizers')
logger.info('Logger Successfully Initiated')

# Listing Fixtures already loaded to database
A = game_ids_already_loaded(schema, 'fixtures')
if A is None:
	logger.error('Could not read the loaded fixture IDs; stopping pipeline.')
	raise SystemExit(1)

# Listing all completed fixtures this season
B = matches_completed(season, status, league_id, 'fixtures')
if B is None:
	logger.error('Could not retrieve completed fixture IDs; stopping pipeline.')
	raise SystemExit(1)

# Fixtures which are completed but not in our database yet
new_fixtures= list(set(B) - set(A))
           
# Extracting fixtures
if not extract_new_fixtures(new_fixtures, 4):
	logger.error('Fixture extraction failed; stopping pipeline.')
	raise SystemExit(1)

# Extracting Standings (Commented out for MVP product)
#if not extract_standings(season):
#	logger.error('Standings extraction failed; stopping pipeline.')
#	raise SystemExit(1)

if not upload_to_db():
	logger.error('Raw data upload failed; stopping pipeline.')
	raise SystemExit(1)

if not run_question_generation(int(league_id), int(season), matchweek):
	logger.error('Question pipeline failed; stopping pipeline.')
	raise SystemExit(1)

if not upload_to_db("./generated", 'my_db', 'development'):
	logger.error('Generated question upload failed; stopping pipeline.')
	raise SystemExit(1)

if not remove_matchweek_payload(int(league_id), int(season), matchweek):
	logger.error('Could not remove the matchweek payload file; stopping pipeline.')
	raise SystemExit(1)

if not build_questions_mart():
	logger.error('Questions mart dbt build failed; stopping pipeline.')
	raise SystemExit(1)