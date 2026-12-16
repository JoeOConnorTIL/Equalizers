select
    league,
    season,
    matchweek,
    generated_at,
    model,
    question_id,
    fixture_id,
    topic,
    difficulty,
    age_group,
    question_text,
    working_out,
    final_answer
from {{ ref('stg_unnest__questions') }}
