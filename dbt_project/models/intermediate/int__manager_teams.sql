with source as (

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

group by manager_id, team_id