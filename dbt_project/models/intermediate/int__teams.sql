with source as (
    
    Select distinct
    fixture_id,
    unnest(nested_statistics, recursive:= true) as l1_statistics
    
    from  {{ref('stg_second_level_unnest__fixtures')}}

)

select distinct

    id as team_id,
    "name" as team_name,
    logo as logo_url
    
from source
