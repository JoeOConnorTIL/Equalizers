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
    from {{ ref('mart_match') }}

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
    team_statistics.team_statistics
from team_statistics
left join teams
    on team_statistics.team_id = teams.team_id
left join matches
    on team_statistics.fixture_id = matches.fixture_id
