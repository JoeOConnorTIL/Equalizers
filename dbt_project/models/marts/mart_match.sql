with fixtures as (

    select *
    from {{ ref('int__fixtures') }}

),

home_teams as (

    select
        team_id,
        team_name,
        logo_url
    from {{ ref('int__teams') }}

),

away_teams as (

    select
        team_id,
        team_name,
        logo_url
    from {{ ref('int__teams') }}

),

stadiums as (

    select
        stadium_id,
        stadium_name,
        stadium_location
    from {{ ref('int__stadiums') }}

),

leagues as (

    select
        league_id,
        league_name,
        league_country,
        league_logo_url
    from {{ ref('int__leagues') }}

),

matches as (

    select
        fixtures.fixture_id,
        fixtures.referee,
        fixtures.match_timestamp,
        fixtures.league_id,
        leagues.league_name,
        leagues.league_country,
        leagues.league_logo_url,
        fixtures.season_year,
        fixtures.matchweek,
        fixtures.stadium_id,
        stadiums.stadium_name,
        stadiums.stadium_location,

        fixtures.home_team_id,
        home_teams.team_name as home_team_name,
        home_teams.logo_url as home_team_logo_url,
        fixtures.away_team_id,
        away_teams.team_name as away_team_name,
        away_teams.logo_url as away_team_logo_url,

        fixtures.home_team_goals,
        fixtures.away_team_goals,
        fixtures.home_team_goals_1H,
        fixtures.away_team_goals_1H,
        fixtures.home_team_goals_2H,
        fixtures.away_team_goals_2H,
        fixtures.home_team_goals_ET1H,
        fixtures.away_team_goals_ET1H,
        fixtures.home_team_goals_ET2H,
        fixtures.away_team_goals_ET2H,

        fixtures.home_team_win,
        fixtures.away_team_win
    from fixtures
    left join home_teams
        on fixtures.home_team_id = home_teams.team_id
    left join away_teams
        on fixtures.away_team_id = away_teams.team_id
    left join stadiums
        on fixtures.stadium_id = stadiums.stadium_id
    left join leagues
        on fixtures.league_id = leagues.league_id

)

select
    *,
    case
        when home_team_goals is null or away_team_goals is null then null
        when home_team_goals > away_team_goals then 'home_win'
        when away_team_goals > home_team_goals then 'away_win'
        else 'draw'
    end as match_result
from matches
