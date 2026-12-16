with input AS (
    select * from {{ source('motherduck', 'questions_raw')}}
)

select 
    league,
    season,
    matchweek,
    generated_at,
    model,
    questions
from input