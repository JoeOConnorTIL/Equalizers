with source as (
    
    Select 

        *
    
    from  {{ref('stg_second_level_unnest__fixtures')}}

)

select 
    fixture_id,
    referee,
    --timezone,
    match_timestamp,
    --timestamp,
    --first,
    --second,
    stadium_id,
    --stadium_name,
    --stadium_city,
    --match_status_long,
    --match_status_short,
    --elapsed,
    --extra,
    league_id,
    season_year,
    split_part(matchweek,' - ', 2)::int AS matchweek,
    --standings,
    home_team_id,
    --home_team_name,
    --home_team_logo,
    home_team_win,
    away_team_id,
    --away_team_name,
    --away_team_logo,
    away_team_win,
    home_team_goals,
    away_team_goals,
    home_team_goals_1H,
    away_team_goals_1H,
    home_team_goals_2H,
    away_team_goals_2H,
    home_team_goals_ET1H,
    away_team_goals_ET1H,
    home_team_goals_ET2H,
    away_team_goals_ET2H,
    --nested_events,
    --nested_lineups,
    --nested_statistics,
    --nested_players

from source