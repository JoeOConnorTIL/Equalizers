with source as (

    select * from {{ref('stg_unnest__players')}}

)

select distinct 
    player_id,
    "name" as player_name,
    photo as photo_url

from source

