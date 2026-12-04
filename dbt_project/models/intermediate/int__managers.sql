with source as (

    select * from {{ref('stg_unnest__lineups')}}

)

select distinct 
 
    manager_id,
    manager_name,
    manager_photo_url

from source



