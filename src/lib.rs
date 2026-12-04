//! The game server. Two entry points share it: `src/main.rs` is a plain HTTP server (your own
//! machine, a container), `api/app.rs` is the same router as one Vercel function.

mod agent;
mod auth;
mod config;
mod core;
mod db;
mod prefs;
mod routes;
mod ui;

use sqlx::PgPool;

pub use routes::router;

/// What every request can reach: the settings and the database.
pub struct State {
    pub config: config::Config,
    pub db: PgPool,
}

impl State {
    /// Reads the settings and connects to the database. The error is a sentence for the operator.
    pub async fn from_env() -> Result<State, String> {
        let config = config::Config::from_env().await?;
        let db = db::connect(&config.database_url)
            .await
            .map_err(|problem| format!("database: {problem}"))?;
        Ok(State { config, db })
    }
}
