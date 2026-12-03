//! The database: one table of entries.

use chrono::{DateTime, NaiveDate, Utc};
use sqlx::{PgPool, postgres::PgPoolOptions};

use crate::core::{Sphere, XP_MANUAL, parse::Parsed, stats::Agg};

pub struct Entry {
    pub id: i64,
    pub at: DateTime<Utc>,
    pub text: String,
    pub action: String,
    pub sphere: Option<Sphere>,
    pub xp: i32,
    pub minutes: Option<i32>,
}

pub async fn connect(url: &str) -> Result<PgPool, sqlx::Error> {
    let pool = PgPoolOptions::new().max_connections(5).connect(url).await?;
    sqlx::migrate!("./migrations").run(&pool).await?;
    Ok(pool)
}

pub async fn add(pool: &PgPool, user: &str, day: NaiveDate, text: &str, parsed: &Parsed) -> Result<(), sqlx::Error> {
    sqlx::query("insert into entries (user_id, day, text, action, sphere, xp, minutes) values ($1, $2, $3, $4, $5, $6, $7)")
        .bind(user)
        .bind(day)
        .bind(text)
        .bind(parsed.action)
        .bind(parsed.sphere.map(Sphere::code))
        .bind(parsed.xp)
        .bind(parsed.minutes)
        .execute(pool)
        .await?;
    Ok(())
}

/// The player's entries of one day, oldest first.
pub async fn day_entries(pool: &PgPool, user: &str, day: NaiveDate) -> Result<Vec<Entry>, sqlx::Error> {
    let rows: Vec<(i64, DateTime<Utc>, String, String, Option<String>, i32, Option<i32>)> = sqlx::query_as(
        "select id, at, text, action, sphere, xp, minutes from entries where user_id = $1 and day = $2 order by id",
    )
    .bind(user)
    .bind(day)
    .fetch_all(pool)
    .await?;
    Ok(rows
        .into_iter()
        .map(|(id, at, text, action, sphere, xp, minutes)| Entry {
            id,
            at,
            text,
            action,
            sphere: sphere.as_deref().and_then(Sphere::from_code),
            xp,
            minutes,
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
