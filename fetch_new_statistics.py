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

def extract_new_statistics(new_matches: list, max_retry: int = 3) -> bool:
  logger.info("Starting extraction for fixture statistics")
  if not new_matches:
    logger.info("No new matches have been completed, ending script")
    return True

  data_dir = "data/statistics"
  try:
    os.makedirs(data_dir, exist_ok=True)
  except OSError:
    logger.exception("Could not create statistics data directory %s", data_dir)
    return False

  headers = {"x-apisports-key": FOOTBALL_API_KEY}
  all_succeeded = True

  for match in new_matches:
    filename = f"{data_dir}/test_statistics_{match}.json"
    saved = False

    for attempt in range(max_retry + 1):
      try:
        response = requests.request(
          "GET",
          f"{base_url}fixtures/statistics?fixture={match}",
          headers=headers,
          data={},
        )
      except requests.RequestException:
        if attempt == max_retry:
          logger.exception("Request failed for statistics fixture %s after retries", match)
          all_succeeded = False
          break
        logger.warning("Statistics request failed for fixture %s; retrying", match)
        time.sleep(6 * (attempt + 1))
        continue

      if response.status_code == 200:
        try:
          with open(filename, "w", encoding="utf-8") as json_file:
            json_file.write(response.text)
          saved = True
          time.sleep(6)
        except OSError:
          logger.exception("Could not save statistics for fixture %s", match)
        break

      if response.status_code == 204:
        logger.error("Statistics API returned no content for match %s", match)
        break

      if attempt == max_retry:
        logger.error(
          "Statistics API returned status %s for match %s after retries",
          response.status_code,
          match,
        )
        break

      logger.warning(
        "Statistics API returned status %s for match %s; retrying",
        response.status_code,
        match,
      )
      time.sleep(6 * (attempt + 1))

    if not saved:
      all_succeeded = False

  return all_succeeded