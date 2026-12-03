mod auth;
mod config;
mod core;
mod db;
mod prefs;
mod routes;
mod ui;

use sqlx::PgPool;

/// What every request can reach: the settings and the database.
pub struct State {
    pub config: config::Config,
    pub db: PgPool,
}

#[tokio::main]
async fn main() {
    let config = config::Config::from_env().unwrap_or_else(|problem| {
        eprintln!("life: {problem}");
        std::process::exit(2);
    });
    let db = db::connect(&config.database_url).await.unwrap_or_else(|problem| {
        eprintln!("life: database: {problem}");
        std::process::exit(2);
    });
    topcoat::start(routes::router(State { config, db })).await.unwrap();
}
