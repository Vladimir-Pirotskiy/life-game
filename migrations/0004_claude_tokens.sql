-- One personal key per player for the MCP connector: Claude records deeds with it.
-- Only a SHA-256 of the key is kept; the key itself is shown once, when it is made.
create table claude_tokens (
    user_id    text        primary key,
    hash       bytea       not null unique,
    -- The player's time zone and language when the key was made: a call from Claude has no cookies.
    tz         text        not null,
    lang       text        not null check (lang in ('ru', 'en')),
    created_at timestamptz not null default now(),
    used_at    timestamptz
);
