//! The database: one table of entries.

use chrono::{DateTime, NaiveDate, Utc};
use sqlx::{PgPool, postgres::PgPoolOptions};

use crate::core::{Part, Sphere, XP_MANUAL, stats::Agg};

pub struct Entry {
    pub id: i64,
    pub at: DateTime<Utc>,
    pub text: String,
    pub action: String,
    pub sphere: Option<Sphere>,
    pub xp: i32,
    pub minutes: Option<i32>,
    /// The agent's short name for an action outside the rule list.
    pub label: Option<String>,
}

pub async fn connect(url: &str) -> Result<PgPool, sqlx::Error> {
    let pool = PgPoolOptions::new().max_connections(5).connect(url).await?;
    sqlx::migrate!("./migrations").run(&pool).await?;
    Ok(pool)
}

/// Saves one deed. `at` is now unless given (a deed taken from an older entry keeps its time).
pub async fn add<'e, E>(executor: E, user: &str, day: NaiveDate, at: Option<DateTime<Utc>>, part: &Part) -> Result<(), sqlx::Error>
where
    E: sqlx::PgExecutor<'e>,
{
    sqlx::query(
        "insert into entries (user_id, day, at, text, action, sphere, xp, minutes, label) values ($1, $2, coalesce($3, now()), $4, $5, $6, $7, $8, $9)",
    )
    .bind(user)
    .bind(day)
    .bind(at)
    .bind(&part.text)
    .bind(part.parsed.action)
    .bind(part.parsed.sphere.map(Sphere::code))
    .bind(part.parsed.xp)
    .bind(part.parsed.minutes)
    .bind(&part.label)
    .execute(executor)
    .await?;
    Ok(())
}

/// The player's entries of one day, oldest first.
pub async fn day_entries(pool: &PgPool, user: &str, day: NaiveDate) -> Result<Vec<Entry>, sqlx::Error> {
    let rows: Vec<(i64, DateTime<Utc>, String, String, Option<String>, i32, Option<i32>, Option<String>)> = sqlx::query_as(
        "select id, at, text, action, sphere, xp, minutes, label from entries where user_id = $1 and day = $2 order by id",
    )
    .bind(user)
    .bind(day)
    .fetch_all(pool)
    .await?;
    Ok(rows
        .into_iter()
        .map(|(id, at, text, action, sphere, xp, minutes, label)| Entry {
            id,
            at,
            text,
            action,
            sphere: sphere.as_deref().and_then(Sphere::from_code),
            xp,
            minutes,
            label,
        })
        .collect())
}

/// Per-day totals of everything the player has recorded.
pub async fn aggregates(pool: &PgPool, user: &str) -> Result<Vec<Agg>, sqlx::Error> {
    let rows: Vec<(NaiveDate, String, Option<String>, i64, i64)> = sqlx::query_as(
        "select day, action, sphere, count(*), coalesce(sum(xp), 0)::bigint from entries where user_id = $1 group by day, action, sphere",
    )
    .bind(user)
    .fetch_all(pool)
    .await?;
    Ok(rows
        .into_iter()
        .map(|(day, action, sphere, count, xp)| Agg {
            day,
            action,
            sphere: sphere.as_deref().and_then(Sphere::from_code),
            count,
            xp,
        })
        .collect())
}

/// Gives an unrecognised entry its sphere. Only the owner's entry, and only while it has none.
pub async fn assign(pool: &PgPool, user: &str, id: i64, sphere: Sphere) -> Result<(), sqlx::Error> {
    sqlx::query("update entries set sphere = $3, xp = $4 where id = $1 and user_id = $2 and sphere is null")
        .bind(id)
        .bind(user)
        .bind(sphere.code())
        .bind(XP_MANUAL)
        .execute(pool)
        .await?;
    Ok(())
}

/// An entry of the player's that still has no sphere: its day, time and text.
pub async fn unsorted(pool: &PgPool, user: &str, id: i64) -> Result<Option<(NaiveDate, DateTime<Utc>, String)>, sqlx::Error> {
    sqlx::query_as("select day, at, text from entries where id = $1 and user_id = $2 and sphere is null")
        .bind(id)
        .bind(user)
        .fetch_optional(pool)
        .await
}

/// Puts the deeds the agent read in place of an entry that had no sphere, all or nothing.
/// Nothing happens when the entry is gone or was sorted meanwhile.
pub async fn replace(pool: &PgPool, user: &str, id: i64, parts: &[Part]) -> Result<(), sqlx::Error> {
    let mut tx = pool.begin().await?;
    let old: Option<(NaiveDate, DateTime<Utc>)> =
        sqlx::query_as("delete from entries where id = $1 and user_id = $2 and sphere is null returning day, at")
            .bind(id)
            .bind(user)
            .fetch_optional(&mut *tx)
            .await?;
    let Some((day, at)) = old else {
        return Ok(());
    };
    for part in parts {
        add(&mut *tx, user, day, Some(at), part).await?;
    }
    tx.commit().await
}

/// Removes the player's latest entry, when it is the one named and belongs to `day`.
pub async fn undo(pool: &PgPool, user: &str, id: i64, day: NaiveDate) -> Result<(), sqlx::Error> {
    sqlx::query(
        "delete from entries where id = $1 and user_id = $2 and day = $3 and id = (select max(id) from entries where user_id = $2)",
    )
    .bind(id)
    .bind(user)
    .bind(day)
    .execute(pool)
    .await?;
    Ok(())
}

/// The player's key for the MCP connector, when there is one: when it was made and last used.
pub async fn claude_token(pool: &PgPool, user: &str) -> Result<Option<(DateTime<Utc>, Option<DateTime<Utc>>)>, sqlx::Error> {
    sqlx::query_as("select created_at, used_at from claude_tokens where user_id = $1")
        .bind(user)
        .fetch_optional(pool)
        .await
}

/// Makes the player's key, replacing an older one: only one link to the game works at a time.
pub async fn set_claude_token(pool: &PgPool, user: &str, hash: &[u8], tz: &str, lang: &str) -> Result<(), sqlx::Error> {
    sqlx::query(
        "insert into claude_tokens (user_id, hash, tz, lang) values ($1, $2, $3, $4)
         on conflict (user_id) do update set hash = $2, tz = $3, lang = $4, created_at = now(), used_at = null",
    )
    .bind(user)
    .bind(hash)
    .bind(tz)
    .bind(lang)
    .execute(pool)
    .await?;
    Ok(())
}

pub async fn drop_claude_token(pool: &PgPool, user: &str) -> Result<(), sqlx::Error> {
    sqlx::query("delete from claude_tokens where user_id = $1").bind(user).execute(pool).await?;
    Ok(())
}

/// Whose key this is: the player, their time zone and language. Marks the key as used.
pub async fn claude_token_owner(pool: &PgPool, hash: &[u8]) -> Result<Option<(String, String, String)>, sqlx::Error> {
    sqlx::query_as("update claude_tokens set used_at = now() where hash = $1 returning user_id, tz, lang")
        .bind(hash)
        .fetch_optional(pool)
        .await
}
