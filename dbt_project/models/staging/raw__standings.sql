with input AS (
    select * from {{ source('motherduck', 'standings_raw')}}
)

,

l1 as (
select 
    --get, 
    --parameters, 
    --errors, 
    --results,
    --paging, 
    --response,
    unnest(response, recursive:= true)
from input
)

select
    id as team_id,
    --name,
    --country,
    --logo, 
    --flag, 
    season, 
    --standings,
    unnest(standings, recursive:= true)
from l1