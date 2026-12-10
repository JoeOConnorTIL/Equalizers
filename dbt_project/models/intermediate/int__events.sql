with source as (

    select *
    from {{ ref('stg_unnest__events') }}

)

select
    fixture_id,
    game_minute,
    added_time,
    team_id,
    team_name,

    event_type,
    event_detail,
    extra_detail,

    player_id as primary_player_id,
    player_name as primary_player_name,
    second_player_id as related_player_id,
    second_player_name as related_player_name,

    case
        when lower(trim(event_type)) = 'goal' then 'goal'
        when lower(trim(event_type)) = 'card' then 'card'
        when lower(trim(event_type)) = 'subst' then 'substitution'
        when lower(trim(event_type)) = 'var' then 'var'
        else 'other'
    end as normalized_event_type,

    case
        when lower(trim(event_type)) = 'goal'
            and lower(trim(event_detail)) = 'own goal'
            then 'own_goal_scorer'
        when lower(trim(event_type)) = 'goal'
            and lower(trim(event_detail)) = 'missed penalty'
            then 'penalty_taker'
        when lower(trim(event_type)) = 'goal'
            and lower(trim(event_detail)) like '%penalty%'
            then 'penalty_scorer'
        when lower(trim(event_type)) = 'goal'
            then 'goal_scorer'
        when lower(trim(event_type)) = 'subst'
            then 'player_off'
        when lower(trim(event_type)) = 'card'
            then 'carded_player'
        when lower(trim(event_type)) = 'var'
            then 'review_subject'
        else 'participant'
    end as primary_role,

    case
        when lower(trim(event_type)) = 'goal'
            and second_player_id is not null
            then 'assist_provider'
        when lower(trim(event_type)) = 'subst'
            and second_player_id is not null
            then 'player_on'
        else null
    end as related_role,

    case
        when lower(trim(event_type)) = 'goal'
            then 'goal'
        when lower(trim(event_type)) = 'card'
            then 'disciplinary'
        when lower(trim(event_type)) = 'subst'
            then 'lineup_change'
        when lower(trim(event_type)) = 'var'
            then 'review'
        else 'event'
    end as event_category

from source
