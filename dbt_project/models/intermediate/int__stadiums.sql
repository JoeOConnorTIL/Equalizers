with source as (
    
    Select 

        *
    
    from  {{ref('stg_second_level_unnest__fixtures')}}

)

select distinct

    stadium_id,
    stadium_name,
    stadium_city AS stadium_location,

from source