with source as (
    
    Select distinct
    fixture_id,
    match_timestamp,
    unnest(nested_players, recursive:= true)
    
    from  {{ref('stg_second_level_unnest__fixtures')}}

)
,
s1 as (

    select 
        fixture_id, 
        id as team_id, 
        update as updated_timestamp,
        match_timestamp,
        unnest(players, recursive:= true)

    from source

)
,
s2 as (

    select
        fixture_id,
        match_timestamp,
        team_id,
        updated_timestamp,
        id AS player_id,
        name,
        photo,
        statistics

    from s1

)

select * from s2