with player_stats as (

    select *
    from {{ ref('int__player_statistics') }}

),

players as (

    select
        player_id,
        player_name,
        photo_url
    from {{ ref('int__players') }}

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
    player_stats.fixture_id,
    player_stats.team_id,
    teams.team_name,
    teams.logo_url as team_logo_url,
    case
        when player_stats.team_id = matches.home_team_id then 'home'
        when player_stats.team_id = matches.away_team_id then 'away'
        else null
    end as team_side,
    player_stats.player_id,
    players.player_name,
    players.photo_url as player_photo_url,
    player_stats.shirt_number,
    player_stats.position,

    try_cast(player_stats.minutes_played as integer) as minutes_played,
    try_cast(player_stats.rating as double) as rating,
    player_stats.captain,
    player_stats.substitute,

    try_cast(player_stats.offsides as integer) as offsides,
    try_cast(player_stats.shots as integer) as shots,
    try_cast(player_stats.shots_on_target as integer) as shots_on_target,
    try_cast(player_stats.goals as integer) as goals,
    try_cast(player_stats.conceded as integer) as goals_conceded,
    try_cast(player_stats.assists as integer) as assists,
    try_cast(player_stats.saves as integer) as saves,

    try_cast(player_stats.passes_attempted as integer) as passes_attempted,
    try_cast(player_stats.key_passes as integer) as key_passes,
    try_cast(player_stats.passes_completed as integer) as passes_completed,

    try_cast(player_stats.tackles_total as integer) as tackles_total,
    try_cast(player_stats.blocks as integer) as blocks,
    try_cast(player_stats.interceptions as integer) as interceptions,
    try_cast(player_stats.duels_total as integer) as duels_total,
    try_cast(player_stats.duels_won as integer) as duels_won,
    try_cast(player_stats.dribbles_attempted as integer) as dribbles_attempted,
    try_cast(player_stats.successful_dribbles as integer) as successful_dribbles,
    try_cast(player_stats.dribbled_past_count as integer) as dribbled_past_count,

    try_cast(player_stats.fouls_drawn as integer) as fouls_drawn,
    try_cast(player_stats.fouls_committed as integer) as fouls_committed,
    try_cast(player_stats.yellow_cards as integer) as yellow_cards,
    try_cast(player_stats.red_cards as integer) as red_cards,
    try_cast(player_stats.pens_scored as integer) as penalties_scored,
    try_cast(player_stats.pens_missed as integer) as penalties_missed,
    try_cast(player_stats.pens_saved as integer) as penalties_saved,

    case
        when player_stats.yellow_cards is null then null
        when try_cast(player_stats.yellow_cards as integer) > 0 then true
        else false
    end as yellow_card_received,
    case
        when player_stats.red_cards is null then null
        when try_cast(player_stats.red_cards as integer) > 0 then true
        else false
    end as red_card_received,

    matches.league_id,
    matches.league_name,
    matches.season_year,
    matches.matchweek,
    matches.match_timestamp,

    json_object(
        'minutes_played', try_cast(player_stats.minutes_played as integer),
        'shirt_number', try_cast(player_stats.shirt_number as integer),
        'position', player_stats.position,
        'rating', try_cast(player_stats.rating as double),
        'captain', player_stats.captain,
        'substitute', player_stats.substitute,
        'offsides', try_cast(player_stats.offsides as integer),
        'shots', try_cast(player_stats.shots as integer),
        'shots_on_target', try_cast(player_stats.shots_on_target as integer),
        'goals', try_cast(player_stats.goals as integer),
        'goals_conceded', try_cast(player_stats.conceded as integer),
        'assists', try_cast(player_stats.assists as integer),
        'saves', try_cast(player_stats.saves as integer),
        'passes_attempted', try_cast(player_stats.passes_attempted as integer),
        'key_passes', try_cast(player_stats.key_passes as integer),
        'passes_completed', try_cast(player_stats.passes_completed as integer),
        'tackles_total', try_cast(player_stats.tackles_total as integer),
        'blocks', try_cast(player_stats.blocks as integer),
        'interceptions', try_cast(player_stats.interceptions as integer),
        'duels_total', try_cast(player_stats.duels_total as integer),
        'duels_won', try_cast(player_stats.duels_won as integer),
        'dribbles_attempted', try_cast(player_stats.dribbles_attempted as integer),
        'successful_dribbles', try_cast(player_stats.successful_dribbles as integer),
        'dribbled_past_count', try_cast(player_stats.dribbled_past_count as integer),
        'fouls_drawn', try_cast(player_stats.fouls_drawn as integer),
        'fouls_committed', try_cast(player_stats.fouls_committed as integer),
        'yellow_cards', try_cast(player_stats.yellow_cards as integer),
        'yellow_card_received', case
            when player_stats.yellow_cards is null then null
            when try_cast(player_stats.yellow_cards as integer) > 0 then true
            else false
        end,
        'red_cards', try_cast(player_stats.red_cards as integer),
        'red_card_received', case
            when player_stats.red_cards is null then null
            when try_cast(player_stats.red_cards as integer) > 0 then true
            else false
        end,
        'penalties_scored', try_cast(player_stats.pens_scored as integer),
        'penalties_missed', try_cast(player_stats.pens_missed as integer),
        'penalties_saved', try_cast(player_stats.pens_saved as integer)
    ) as player_statistics_normalized

from player_stats
left join players
    on player_stats.player_id = players.player_id
left join teams
    on player_stats.team_id = teams.team_id
left join matches
    on player_stats.fixture_id = matches.fixture_id
