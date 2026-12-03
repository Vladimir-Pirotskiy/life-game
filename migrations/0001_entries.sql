-- Everything the player records. Quests, levels and charts are computed from these rows.
create table entries (
    id       bigint generated always as identity primary key,
    -- The Clerk user id (`sub` of the session token).
    user_id  text        not null,
    at       timestamptz not null default now(),
    -- The player's local calendar day at the moment of the entry.
    day      date        not null,
    text     text        not null check (char_length(text) between 1 and 280),
    action   text        not null,
    sphere   text        check (sphere in ('h', 'm', 'g', 'e', 'd')),
    xp       integer     not null check (xp between 0 and 1000),
    minutes  integer     check (minutes between 1 and 1440)
);

create index entries_user_day on entries (user_id, day);
