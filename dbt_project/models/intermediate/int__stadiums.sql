with source as (

    select *
    from {{ ref('stg_second_level_unnest__fixtures') }}

),

ranked as (

    select
        stadium_id,
        stadium_name,
        stadium_city as stadium_location,
        row_number() over (
            partition by stadium_id
            order by match_timestamp desc nulls last, stadium_name
        ) as row_num
    from source
    where stadium_id is not null

)

select
    stadium_id,
    stadium_name,
    stadium_location
from ranked
where row_num = 1