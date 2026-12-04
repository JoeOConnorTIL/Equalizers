with source as (
    
    Select 

        *
    
    from  {{ref('stg_second_level_unnest__fixtures')}}

)

select distinct
    
    league_id,
    league_name,
    league_country,
    league_logo_url

from source