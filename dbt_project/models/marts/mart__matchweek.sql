with sorted_players as (

    select *
    from {{ ref('mart__player_match_stats') }}

),

player_objects as (

    select
        fixture_id,
        team_id,
        json_group_array(
            json_object(
                'player_id', player_id,
                'player_name', player_name,
                'player_photo_url', player_photo_url,
                'shirt_number', shirt_number,
                'position', position,
                'minutes_played', minutes_played,
                'rating', rating,
                'captain', captain,
                'substitute', substitute,
                'goals', goals,
                'assists', assists,
                'shots', shots,
                'shots_on_target', shots_on_target,
                'passes_attempted', passes_attempted,
                'passes_completed', passes_completed,
                'key_passes', key_passes,
                'tackles_total', tackles_total,
                'yellow_cards', yellow_cards,
                'red_cards', red_cards,
                'statistics', player_statistics_normalized
            )
        ) as players
    from sorted_players
    group by
        fixture_id,
        team_id

),

team_objects as (

    select
        team_stats.fixture_id,
        team_stats.league_id,
        team_stats.league_name,
        team_stats.season_year,
        team_stats.matchweek,
        json_group_array(
            json_object(
                'team_id', team_stats.team_id,
                'team_name', team_stats.team_name,
                'team_logo_url', team_stats.team_logo_url,
                'team_side', team_stats.team_side,
                'statistics', team_stats.team_statistics_normalized,
                'players', coalesce(player_objects.players, '[]'::json)
            )
        ) as teams
    from {{ ref('mart__team_match_stats') }} as team_stats
    left join player_objects
        on team_stats.fixture_id = player_objects.fixture_id
        and team_stats.team_id = player_objects.team_id
    group by
        team_stats.fixture_id,
        team_stats.league_id,
        team_stats.league_name,
        team_stats.season_year,
        team_stats.matchweek

),

event_objects as (

    select
        fixture_id,
        json_group_array(
            json_object(
                'game_minute', game_minute,
                'added_time', added_time,
                'team_id', team_id,
                'team_name', team_name,
                'event_type', event_type,
                'event_detail', event_detail,
                'normalized_event_type', normalized_event_type,
                'event_category', event_category,
                'extra_detail', extra_detail,
                'primary_player', case
                    when primary_player_id is null and primary_player_name is null then null
                    else json_object(
                        'role', primary_role,
                        'player_id', primary_player_id,
                        'player_name', primary_player_name
                    )
                end,
                'related_player', case
                    when related_player_id is null and related_player_name is null then null
                    else json_object(
                        'role', related_role,
                        'player_id', related_player_id,
                        'player_name', related_player_name
                    )
                end
            )
        ) as events
    from {{ ref('int__events') }}
    group by fixture_id

),

fixture_objects as (

    select
        matches.league_id,
        matches.league_name,
        matches.season_year,
        matches.matchweek,
        json_group_array(
            json_object(
                'fixture_id', matches.fixture_id,
                'referee', matches.referee,
                'match_timestamp', matches.match_timestamp,
                'stadium_id', matches.stadium_id,
                'stadium_name', matches.stadium_name,
                'stadium_location', matches.stadium_location,
                'home_team', json_object(
                    'team_id', matches.home_team_id,
                    'team_name', matches.home_team_name,
                    'team_logo_url', matches.home_team_logo_url,
                    'goals', matches.home_team_goals
                ),
                'away_team', json_object(
                    'team_id', matches.away_team_id,
                    'team_name', matches.away_team_name,
                    'team_logo_url', matches.away_team_logo_url,
                    'goals', matches.away_team_goals
                ),
                'goals_half_time', json_object(
                    'home', matches.home_team_goals_1H,
                    'away', matches.away_team_goals_1H
                ),
                'goals_full_time', json_object(
                    'home', matches.home_team_goals,
                    'away', matches.away_team_goals
                ),
                'match_result', matches.match_result,
                'teams', coalesce(team_objects.teams, '[]'::json),
                'events', coalesce(event_objects.events, '[]'::json)
            )
        ) as fixtures,
        count(*) as fixture_count,
        coalesce(sum(
            case
                when matches.home_team_goals is not null
                 and matches.away_team_goals is not null
                then matches.home_team_goals + matches.away_team_goals
                else 0
            end
        ), 0) as goal_count,
        coalesce(sum(case when matches.match_result = 'home_win' then 1 else 0 end), 0) as home_win_count,
        coalesce(sum(case when matches.match_result = 'away_win' then 1 else 0 end), 0) as away_win_count,
        coalesce(sum(case when matches.match_result = 'draw' then 1 else 0 end), 0) as draw_count,
        min(matches.match_timestamp) as first_match_timestamp,
        max(matches.match_timestamp) as last_match_timestamp
    from {{ ref('mart__match') }} as matches
    left join team_objects
        on matches.fixture_id = team_objects.fixture_id
    left join event_objects
        on matches.fixture_id = event_objects.fixture_id
    group by
        matches.league_id,
        matches.league_name,
        matches.season_year,
        matches.matchweek

)

select
    league_id,
    league_name,
    season_year,
    matchweek,
    fixture_count,
    goal_count,
    home_win_count,
    away_win_count,
    draw_count,
    first_match_timestamp,
    last_match_timestamp,
    json_object(
        'league_id', league_id,
        'league_name', league_name,
        'season_year', season_year,
        'matchweek', matchweek,
        'fixture_count', fixture_count,
        'goal_count', goal_count,
        'home_win_count', home_win_count,
        'away_win_count', away_win_count,
        'draw_count', draw_count,
        'fixtures', fixtures
    ) as matchweek_payload
from fixture_objects
