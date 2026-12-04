with source as (
    
    Select distinct
    fixture_id,
    match_timestamp,
    unnest(nested_lineups, recursive:= true)
    
    from  {{ref('stg_second_level_unnest__fixtures')}}

),

renamed as (

    select
        fixture_id,
        match_timestamp,
        id,
        name,
        --logo,
        --primary,
        --number,
        --border,
        --primary_1,
        --number_1,
        --border_1,
        id_1 AS manager_id,
        name_1 AS manager_name,
        photo AS manager_photo_url,
        formation,
        startxi,
        substitutes

    from source

)

select * from renamed