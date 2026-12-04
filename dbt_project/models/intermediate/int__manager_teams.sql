{# with source as (

    select * from {{ref('stg_unnest__lineups')}}

)

select
    --fixture_id,
    id AS team_id,
    --name,
    --logo,
    --primary,
    --number,
    --border,
    --primary_1,
    --number_1,
    --border_1,
    manager_id,
    --name_1 AS manager_name,
    --photo AS manager_photo_url,
    --formation,
    --startxi,
    --substitutes
    min(fixture_id) as valid_from_fixture,
    max(fixture_id) as valid_to_fixture

from source

group by manager_id, team_id #}

with source as (

    select
        manager_id,
        id as team_id,
        fixture_id,
        match_timestamp::timestamp as match_timestamp
    from {{ ref('stg_unnest__lineups') }} 
    where manager_id is not null

),

lagged as (

    select
        manager_id,
        team_id,
        fixture_id,
        match_timestamp,
        lag(team_id) over (
            partition by manager_id
            order by match_timestamp, fixture_id
        ) as prev_team_id
    from source

),

stint_flags as (

    select
        manager_id,
        team_id,
        fixture_id,
        match_timestamp,
        case
            when prev_team_id is null or team_id != prev_team_id then 1
            else 0
        end as is_new_stint
    from lagged

),

stints as (

    select
        manager_id,
        team_id,
        fixture_id,
        match_timestamp,
        sum(is_new_stint) over (
            partition by manager_id
            order by match_timestamp, fixture_id
            rows between unbounded preceding and current row
        ) as stint_id
    from stint_flags

)

select
    manager_id,
    team_id,
    stint_id,
    min(match_timestamp) as valid_from_timestamp,
    max(match_timestamp) as valid_to_timestamp,
    arg_min(fixture_id, match_timestamp) as valid_from_fixture,
    arg_max(fixture_id, match_timestamp) as valid_to_fixture
from stints
group by all