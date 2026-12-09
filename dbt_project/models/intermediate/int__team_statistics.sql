with source as (
    
    Select distinct
    fixture_id,
    unnest(nested_statistics, recursive:= true) as l1_statistics
    
    from  {{ref('stg_second_level_unnest__fixtures')}}

)
,
l2 as 
(

select 
    fixture_id,
    id AS team_id,
    unnest(statistics, recursive:= true)
from source

)
,
l3 as
(
    select
        fixture_id,
        team_id,
        type,
        value

    from l2
)

select * from l3