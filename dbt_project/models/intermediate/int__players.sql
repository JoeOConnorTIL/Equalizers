with source as (

    select * from {{ ref('stg_unnest__players') }}

),

ranked as (

    select
        player_id,
        name as player_name,
        photo as photo_url,
        row_number() over (
            partition by player_id
            order by updated_timestamp desc nulls last,
                match_timestamp desc nulls last,
                name
        ) as row_num
    from source
    where player_id is not null

)

select
    player_id,
    player_name,
    photo_url
from ranked
where row_num = 1

