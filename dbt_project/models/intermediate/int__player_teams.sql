{#
with source as (

    select * from {{ref('stg_unnest__players')}}

)

select
    --fixture_id,
    player_id,
    --"name" as player_name,
    team_id,
    --updated_timestamp,
    --photo as photo_url,
    min(fixture_id) as valid_from_fixture,
    max(fixture_id) as valid_to_fixture

from source

group by player_id, team_id
#}




with source as (

    select * from {{ ref('stg_unnest__players') }}

),

lagged as (

    select
        player_id,
        team_id,
        fixture_id,
        cast(match_timestamp as timestamp) as match_ts,
        lag(team_id) over (
            partition by player_id 
            order by cast(match_timestamp as timestamp), fixture_id
        ) as prev_team_id
    from source

),

stint_flags as (

    select
        player_id,
        team_id,
        fixture_id,
        match_ts,
        case 
            when prev_team_id is null or team_id != prev_team_id then 1 
            else 0 
        end as is_new_stint
    from lagged

),

stints as (

    select
        player_id,
        team_id,
        fixture_id,
        match_ts,
        sum(is_new_stint) over (
            partition by player_id 
            order by match_ts, fixture_id
            rows between unbounded preceding and current row
        ) as stint_id
    from stint_flags

)

select
    player_id,
    team_id,
    stint_id,
    min(match_ts) as valid_from_timestamp,
    max(match_ts) as valid_to_timestamp,
    min(fixture_id) as first_fixture_id,
    max(fixture_id) as last_fixture_id
from stints
group by 
    player_id, 
    team_id, 
    stint_id