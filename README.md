# Equalizers

This is the MVP of a pipeline I built to turn Premier League match data into weekly maths questions for primary school children. It was built for a real education product, but I have left the commercial details out of this repo. The point of sharing it is to show the process.

The pipeline pulls football data from an API, models it in MotherDuck using dbt, uses an LLM to generate questions from the modelled data, checks the output in code, and then loads the questions back into the warehouse so there is one row per question in a mart table.

## What this demonstrates

- **Ingestion in Python.** Fixture data comes from the API-Football API, including the team and player statistics nested in each fixture response. Loading is incremental, so the pipeline checks which fixtures are already in the warehouse and only fetches completed matches that are missing.
- **Modelling with dbt.** Raw JSON is landed in MotherDuck (DuckDB) and modelled through staging and intermediate layers into marts. The question generator reads from one modelled matchweek payload instead of working directly from raw API responses. There is more detail on this in the [dbt project README](dbt_project/README.md).
- **LLM generation with proper controls.** Questions are generated with Google Gemini using a strict Pydantic schema, so fields like topic, difficulty and age group can only take allowed values. The prompt only lets the model use numbers that are actually in the matchweek data, and it has to show its working before giving a final answer.
- **Validation and retries.** No output is loaded just because the model produced it. The output is checked in code for things like the right number of questions, the right age group split, sequential IDs and duplicate questions. If it fails, it retries up to three times, and if it still fails the pipeline stops rather than loading bad data.
- **Lineage.** Each generated file records the league, season, matchweek, when it was generated and which model was used. Any question in the mart can therefore be traced back to the matchweek and model version that produced it.
- **Orchestration and error handling.** Everything runs from one central script, `main.py`, with stages executed in dependency order. Each stage logs what it is doing, and if a stage fails the rest do not run. API calls also retry if a request fails or comes back with a bad status code.
- **Thinking about the end product.** Questions are stored with topic, difficulty, age group, working out and final answer as separate fields, so they can be rendered directly into the weekly output and answer sheet.

## How it works

```mermaid
flowchart LR
    A[API-Football API<br/>fixtures with nested statistics] --> B[Python ingestion<br/>incremental, retries, logging]
    B --> C[(MotherDuck / DuckDB<br/>raw tables)]
    C --> D[dbt models<br/>staging to marts]
    D --> E[mart__matchweek<br/>modelled matchweek payload]
    E --> F[Gemini question generation<br/>Pydantic schema and validation]
    F --> G[Generated questions JSON<br/>with lineage metadata]
    G --> H[Upload to warehouse]
    H --> I[(mart__questions<br/>one row per question)]
```

1. **Ingest.** `fetch_new_fixtures.py` pulls the fixture data, which includes events, lineups and team and player statistics nested in the response. `game_ids_already_loaded.py` and `matches_completed.py` work out what is new, so re-runs only fetch what they need to.
2. **Land.** `upload_to_db.py` loads the raw JSON files into MotherDuck. It creates the table on first load and inserts by column name after that.
3. **Model.** The dbt project transforms the raw data into marts. `mart__matchweek` brings together the fixtures, team stats and player stats for one matchweek into a single payload.
4. **Generate.** `question_pipeline.py` builds the matchweek mart, `retrieve_matchweek.py` pulls the payload out, and `LLM_call.py` sends it to Gemini with the curriculum rules, validates what comes back, and saves the accepted questions as JSON.
5. **Load the questions.** The generated questions are uploaded and `mart__questions` is built. This gives a clean, queryable table of every question with its topic, difficulty, age group, working out and answer.

## Tech stack

| Layer | Tools |
| --- | --- |
| Language | Python |
| Ingestion | requests, API-Football API |
| Warehouse | DuckDB / MotherDuck |
| Transformation | dbt |
| LLM generation | Google Gemini, Pydantic for structured output |
| Config | python-dotenv, with secrets kept in a `.env` file that is not committed |

## Repo structure

```
main.py                     # Central script that runs the pipeline stages in order
fetch_new_fixtures.py       # Incremental fixture ingestion
fetch_new_statistics.py     # Statistics ingestion, not currently used (see next steps)
fetch_standings.py          # Standings ingestion, not currently used (see next steps)
matches_completed.py        # Looks up completed fixtures from the API
game_ids_already_loaded.py  # Checks what is already in the warehouse
upload_to_db.py             # Loads raw and generated JSON into MotherDuck
retrieve_matchweek.py       # Pulls out the modelled matchweek payload
LLM_call.py                 # Gemini prompt, schema, validation and retries
question_pipeline.py        # Runs the dbt builds and question generation
logger.py                   # Shared logging setup
dbt_project/                # dbt models, staging through to marts
```

## Running it

Prerequisites are Python 3.11 or later, a MotherDuck account, an API-Football key and a Google Gemini API key.

```bash
pip install -r requirements.txt
```

Create a `.env` file with:

```
FOOTBALL_API_KEY=...
DBT_ENV_SECRET_MOTHERDUCK_TOKEN=...
GEMINI_API_KEY=...
```

Then run:

```bash
python main.py
```

League, season and matchweek are currently set at the top of `main.py`. Logs are written to `ingestion_logs/`.

## Design decisions

- **The LLM does not see raw API data.** It only gets the modelled matchweek payload from dbt. That keeps the prompt smaller, the numbers more trustworthy, and the output reproducible for a given matchweek.
- **Validation happens in code.** The required question structure is enforced by checks in Python, rather than relying on the prompt alone. If the output breaks the rules after three attempts, the run fails.
- **Fail fast.** Each stage reports whether it succeeded, and the main script stops if a stage has failed. This avoids producing output from partially loaded data.
- **Incremental by default.** Ingestion compares completed matches against what is already loaded, so weekly runs are efficient and safe to repeat.

## Status and next steps

The pipeline runs end to end for a chosen matchweek and I have test run it successfully. Ingestion, dbt modelling, question generation with validation, and the questions mart are all in place.

Next steps are to:

- Add league standings. The API only returns the current state of the table, which has not been useful while building this MVP against the 2023 season. The intention is to call the standings endpoint each time a matchweek is completed, snapshot the table at that point, and include it in the matchweek payload, so league table questions are based on the table as it stood that week. This depends on a decision on paying for API access to the current season.
- Render a sample output, questions and answer sheet, directly from `mart__questions`.
- Schedule the weekly run instead of running it manually after the weekend fixtures.
- Pass league, season and matchweek in as arguments instead of editing `main.py`.
- Add dbt tests and source freshness checks.
- Add a human review step before questions go out.

## About me

I am Joe O'Connor, a data engineer and analytics engineer working mainly with Python, SQL and dbt. This repo is the MVP pipeline behind a real education product, shared to show how I approach building something like this end to end.
