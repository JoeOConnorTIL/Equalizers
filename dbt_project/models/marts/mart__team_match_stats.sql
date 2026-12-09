with team_statistics as (

    select
        fixture_id,
        team_id,
        json_group_object(type, value) as team_statistics
    from {{ ref('int__team_statistics') }}
    group by
        fixture_id,
        team_id

),

normalized_values as (

    select
        fixture_id,
        team_id,
        max(case
            when type = 'Ball Possession'
            then try_cast(replace(replace(value::varchar, '"', ''), '%', '') as double)
        end) as possession_pct,
        max(case
            when type = 'Blocked Shots'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as blocked_shots,
        max(case
            when type = 'Corner Kicks'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as corner_kicks,
        max(case
            when type = 'Fouls'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as fouls,
        max(case
            when type = 'Goalkeeper Saves'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as goalkeeper_saves,
        max(case
            when type = 'Offsides'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as offsides,
        max(case
            when type = 'Passes %'
            then try_cast(replace(replace(value::varchar, '"', ''), '%', '') as double)
        end) as pass_accuracy_pct,
        max(case
            when type = 'Passes accurate'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as passes_accurate,
        max(case
            when type = 'Red Cards'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as red_cards,
        max(case
            when type = 'Shots insidebox'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as shots_inside_box,
        max(case
            when type = 'Shots off Goal'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as shots_off_goal,
        max(case
            when type = 'Shots on Goal'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as shots_on_goal,
        max(case
            when type = 'Shots outsidebox'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as shots_outside_box,
        max(case
            when type = 'Total Shots'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as total_shots,
        max(case
            when type = 'Total passes'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as total_passes,
        max(case
            when type = 'Yellow Cards'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as yellow_cards,
        max(case
            when type = 'expected_goals'
            then try_cast(replace(value::varchar, '"', '') as double)
        end) as expected_goals
    from {{ ref('int__team_statistics') }}
    group by
        fixture_id,
        team_id

),

normalized_statistics as (

    select
        fixture_id,
        team_id,
        json_object(
            'possession_pct', possession_pct,
            'blocked_shots', blocked_shots,
            'corner_kicks', corner_kicks,
            'fouls', fouls,
            'goalkeeper_saves', goalkeeper_saves,
            'offsides', offsides,
            'pass_accuracy_pct', pass_accuracy_pct,
            'passes_accurate', passes_accurate,
            'red_cards', red_cards,
            'red_card_received', case
                when red_cards is null then null
                when red_cards > 0 then true
                else false
            end,
            'shots_inside_box', shots_inside_box,
            'shots_off_goal', shots_off_goal,
            'shots_on_goal', shots_on_goal,
            'shots_outside_box', shots_outside_box,
            'total_shots', total_shots,
            'total_passes', total_passes,
            'yellow_cards', yellow_cards,
            'yellow_card_received', case
                when yellow_cards is null then null
                when yellow_cards > 0 then true
                else false
            end,
            'expected_goals', expected_goals
        ) as team_statistics_normalized
    from normalized_values

),

teams as (

    select
        team_id,
        team_name,
        logo_url
    from {{ ref('int__teams') }}

),

matches as (

    select
        fixture_id,
        league_id,
        league_name,
        season_year,
        matchweek,
        match_timestamp,
        home_team_id,
        away_team_id
    from {{ ref('mart__match') }}

)

select
    team_statistics.fixture_id,
    team_statistics.team_id,
    teams.team_name,
    teams.logo_url as team_logo_url,
    case
        when team_statistics.team_id = matches.home_team_id then 'home'
        when team_statistics.team_id = matches.away_team_id then 'away'
        else null
    end as team_side,
    matches.league_id,
    matches.league_name,
    matches.season_year,
    matches.matchweek,
    matches.match_timestamp,
    team_statistics.team_statistics,
    normalized_statistics.team_statistics_normalized
from team_statistics
left join normalized_statistics
    on team_statistics.fixture_id = normalized_statistics.fixture_id
    and team_statistics.team_id = normalized_statistics.team_id
left join teams
    on team_statistics.team_id = teams.team_id
left join matches
    on team_statistics.fixture_id = matches.fixture_id
