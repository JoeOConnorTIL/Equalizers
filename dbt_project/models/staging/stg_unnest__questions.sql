with source as (

    select * from {{ ref('raw__questions') }}

),

renamed as (

    select distinct
        league, 
        season, 
        matchweek, 
        generated_at,
        model, 
        unnest(questions, recursive:= true)
        
    from source

)

select * from renamed