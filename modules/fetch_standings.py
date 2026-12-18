import requests
import os
from dotenv import load_dotenv
import logging
import time

# Premier League is league # 39, Season is defined by the year it starts in i.e. 2026 for 2026/27

base_url = "https://v3.football.api-sports.io/"
new_matches = [1035037, 1035038, 1035039, 1035041]
logger=logging.getLogger()
load_dotenv()
FOOTBALL_API_KEY=os.getenv('FOOTBALL_API_KEY')
season ='2023'

def extract_standings(season: str, max_retry: int = 3) -> bool:
  logger.info("Starting standings extraction")
  data_dir = "data/standings"
  try:
    os.makedirs(data_dir, exist_ok=True)
  except OSError:
    logger.exception("Could not create standings data directory %s", data_dir)
    return False

  headers = {"x-apisports-key": FOOTBALL_API_KEY}
  filename = f"{data_dir}/test_standings_{season}.json"

  for attempt in range(max_retry + 1):
    try:
      response = requests.request(
        "GET",
        f"{base_url}standings?league=39&season={season}",
        headers=headers,
        data={},
      )
    except requests.RequestException:
      if attempt == max_retry:
        logger.exception("Standings request failed for season %s after retries", season)
        return False
      logger.warning("Standings request failed for season %s; retrying", season)
      time.sleep(6 * (attempt + 1))
      continue

    if response.status_code == 200:
      try:
        with open(filename, "w", encoding="utf-8") as json_file:
          json_file.write(response.text)
      except OSError:
        logger.exception("Could not save standings for season %s", season)
        return False

      time.sleep(6)
      return True

    if response.status_code == 204:
      logger.error("Standings API returned no content for season %s", season)
      return False

    if attempt == max_retry:
      logger.error(
        "Standings API returned status %s for season %s after retries",
        response.status_code,
        season,
      )
      return False

    logger.warning(
      "Standings API returned status %s for season %s; retrying",
      response.status_code,
      season,
    )
    time.sleep(6 * (attempt + 1))

  return False
