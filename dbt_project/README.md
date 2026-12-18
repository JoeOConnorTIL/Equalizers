# dbt project

This is the dbt project behind the Equalizers pipeline. It takes the raw football API data landed in MotherDuck and models it into a set of marts that the rest of the pipeline can actually use. The most important of these are `mart__matchweek`, which feeds the question generation, and `mart__questions`, which is where the generated questions end up.

For the wider pipeline, see the [main README](../README.md).

## Why dbt

The API data arrives as deeply nested JSON. A single fixture response contains the match details, both teams, goals, events, lineups, team statistics and player statistics all nested inside each other. I did not want the Python scripts or the LLM prompt dealing with that structure directly, so dbt handles the transformation in layers. Each layer has one job, and by the time the data reaches the marts it is in a shape that is easy to query and easy to trust.

## Model flow

```mermaid
flowchart LR
    subgraph Sources
        S1[(fixtures_raw)]
        S2[(questions_raw)]
    end
    subgraph Staging["Staging (views)"]
        ST1[raw__fixtures]
        ST2[stg_first_level_unnest__fixtures]
        ST3[stg_second_level_unnest__fixtures]
        ST4[stg_unnest__events / lineups / players]
        ST5[raw__questions]
        ST6[stg_unnest__questions]
    end
    subgraph Intermediate["Intermediate (tables)"]
        I1[int__fixtures / teams / players]
        I2[int__leagues / stadiums / managers / events]
        I3[int__team_statistics]
        I4[int__player_statistics]
    end
    subgraph Marts["Marts (tables)"]
        M1[mart__match]
        M2[mart__team_match_stats]
        M3[mart__player_match_stats]
        M4[mart__matchweek]
        M5[mart__questions]
    end
    S1 --> ST1 --> ST2 --> ST3
    ST3 --> ST4
    ST3 --> I1
    ST4 --> I2
    ST4 --> I3
    ST4 --> I4
    I1 --> M1
    I3 --> M2
    I4 --> M3
    M1 --> M4
    M2 --> M4
    M3 --> M4
    S2 --> ST5 --> ST6 --> M5
    M4 -.->|payload sent to LLM| LLM[Question generation]
    LLM -.->|generated questions uploaded| S2
```

## How the models are structured

There are 25 models across three layers.

### Sources

Raw tables are declared as dbt sources in `models/staging/sources.yml`, with descriptions of what each table and key column contains:

- `fixtures_raw`: raw fixture API responses, including nested match, team, event, lineup and statistics payloads. Team and player statistics come from inside this payload, so there is no separate statistics source in use at the moment
- `questions_raw`: generated question batches uploaded back into the warehouse, including the batch metadata and the nested array of questions

### Staging

Staging models are materialised as views. Their job is to unnest the nested JSON and get the data into flat, typed columns without changing its meaning. Because the fixture payload is nested several levels deep, this happens in stages:

- `raw__fixtures` and `raw__questions` pull the relevant payloads out of the raw source tables
- `stg_first_level_unnest__fixtures` and `stg_second_level_unnest__fixtures` work through the nested fixture structure level by level
- `stg_unnest__events`, `stg_unnest__lineups` and `stg_unnest__players` unnest the event, lineup and player arrays
- `stg_unnest__questions` unnests the generated questions array so each question becomes its own row

### Intermediate

Intermediate models are materialised as tables. This is where the flattened staging data is shaped into proper entities, one model per concept:

- `int__fixtures`, `int__teams`, `int__players`, `int__leagues`, `int__stadiums`, `int__managers` and `int__events`
- `int__team_statistics` and `int__player_statistics` for match performance data
- `int__player_teams` and `int__manager_teams` for the relationships between people and teams

Keeping this as its own layer means the marts can join clean entities together instead of repeating the same flattening and cleaning logic in several places.

### Marts

Marts are materialised as tables and are built for specific consumers:

- `mart__match`: one row per fixture, with league, stadium, teams, kickoff time and goals by period
- `mart__team_match_stats`: team level statistics per match
- `mart__player_match_stats`: player level statistics per match
- `mart__matchweek`: everything needed for one matchweek assembled into a single payload. This is what the Python pipeline extracts and sends to the LLM, so the model only ever sees clean, modelled data for the relevant fixtures
- `mart__questions`: the generated questions, one row per question, with league, season, matchweek, generation timestamp, model used, topic, difficulty, age group, question text, working out and final answer. This closes the loop, as the output of the LLM becomes a modelled table in the same warehouse as the source data

## Tests and documentation

Models and columns are documented in the YAML files alongside each layer (`staging_models.yml`, `intermediate_models.yml`, `mart_models.yml`), so the purpose of each model and field is written down where the model lives.

Data tests are defined in the same files, including:

- `unique` and `not_null` tests on primary keys and key fields
- `relationships` tests to check foreign keys, for example that the teams and stadium on a match exist in the relevant intermediate models
- `unique_combination_of_columns` tests from dbt_utils where uniqueness applies across several columns rather than one

These run as part of `dbt build`, so a failed test stops the pipeline in the same way a failed model does.

## How it is run

The Python pipeline runs dbt at two points, using selectors so only the models needed at that stage are built:

```bash
dbt build --select +mart__matchweek
dbt build --select +mart__questions
```

The `+` prefix builds the mart and everything upstream of it. The first build prepares the matchweek payload before question generation. The second runs after the generated questions have been uploaded, and builds the questions mart from them.

To run the project on its own:

```bash
cd dbt_project
dbt deps
dbt build
```

The project uses the dbt-duckdb adapter against MotherDuck. Connection details are in `profiles.yml` and the MotherDuck token is read from an environment variable, so no credentials are committed. The codegen package is included in `packages.yml` and was used to help generate model YAML. There is also a small custom macro in `macros/generate_model.sql` that generates a base model skeleton from an existing relation.

## Decisions worth noting

- **Layered modelling over one big model.** It would have been quicker to write a single model that goes straight from raw JSON to the matchweek payload, but it would have been hard to debug and impossible to reuse. The staging, intermediate and mart split means each step can be checked on its own.
- **Views for staging, tables after that.** Staging is light transformation, so views are fine. Intermediate models and marts are queried repeatedly and joined together, so they are built as tables.
- **The LLM input is a mart.** Question generation reads from `mart__matchweek` rather than raw data. That keeps the prompt focused on one matchweek of clean data and makes the generation reproducible.
- **Generated output is modelled too.** Questions come back into the warehouse as a source and go through the same staging and mart process as everything else, with tests and lineage fields, instead of sitting in a folder of JSON files.

## Next steps

- **Incremental models.** Intermediate models and marts are currently rebuilt in full on each run, which is fine at MVP scale. As the database grows past a certain point, with more seasons, leagues and generated questions, I would move the larger models to incremental materialisation so each run only processes new or changed records instead of rebuilding whole tables.
