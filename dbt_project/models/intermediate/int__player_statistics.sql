with source as (
    
    Select
    fixture_id,
    team_id,
    player_id,
    unnest(statistics, recursive:= true)
    
    from  {{ref('stg_unnest__players')}}

)

   select
        fixture_id,
        team_id,
        player_id,
        minutes AS minutes_played,
        number AS shirt_number,
        position,
        rating,
        captain,
        substitute,
        offsides,
        total AS shots,
        "on" AS shots_on_target,
        total_1 AS goals,
        conceded,
        assists,
        saves,
        total_2 AS passes_attempted,
        key AS key_passes,
        accuracy AS passes_completed,
        total_3 AS tackles_total,
        blocks,
        interceptions,
        total_4 AS duels_total,
        won AS duels_won,
        attempts AS dribbles_attempted,
        success AS successful_dribbles,
        past AS dribbled_past_count,
        drawn AS fouls_drawn,
        committed AS fouls_committed,
        yellow AS yellow_cards,
        red AS red_cards,
        --won_1,
        --commited,
        scored AS pens_scored,
        missed AS pens_missed,
        saved AS pens_saved
        
    from source