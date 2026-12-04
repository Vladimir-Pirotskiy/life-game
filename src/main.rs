//! The game as a plain HTTP server: `HOST` and `PORT` pick the address, the asset bundle sits
//! next to the executable.

use std::process::exit;

use topcoat::asset::AssetBundle;

#[tokio::main]
async fn main() {
    let state = life::State::from_env().await.unwrap_or_else(|problem| {
        eprintln!("life: {problem}");
        exit(2);
    });
    let assets = AssetBundle::load().unwrap_or_else(|problem| {
        eprintln!("life: assets: {problem} (run `topcoat asset bundle` after building)");
        exit(2);
    });
    topcoat::start(life::router(state, assets)).await.unwrap();
}
