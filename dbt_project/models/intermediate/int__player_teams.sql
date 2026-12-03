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