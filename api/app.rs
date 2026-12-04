//! The game as one Vercel function. `vercel.json` sends the game's URLs here; the mockup site
//! next to it stays static.
//!
//! `build.sh` compiles this binary and bundles its assets into `dist/assets`, and Vercel ships
//! that directory beside the executable.

use std::{env, process::exit};

use topcoat::{
    asset::AssetBundle,
    router::{Body, Router, StatusCode, to_bytes},
};
use vercel_runtime::{Error, Request, Response, run, service_fn};

/// Where `build.sh` writes the bundle, relative to the executable.
const ASSETS: &str = "dist/assets";

#[tokio::main]
async fn main() -> Result<(), Error> {
    let state = life::State::from_env().await.unwrap_or_else(|problem| {
        eprintln!("life: {problem}");
        exit(2);
    });
    let dir = env::current_exe()?.parent().map(|dir| dir.join(ASSETS)).unwrap_or_else(|| ASSETS.into());
    let assets = AssetBundle::load_dir(&dir).unwrap_or_else(|problem| {
        eprintln!("life: assets at {}: {problem}", dir.display());
        exit(2);
    });
    let router = life::router(state, assets);
    run(service_fn(move |request: Request| {
        let router = router.clone();
        async move { respond(&router, request).await }
    }))
    .await
}

/// Vercel wants the whole response at once; every page here is small.
async fn respond(router: &Router, request: Request) -> Response<Vec<u8>> {
    let (parts, body) = router.handle(request.map(Body::new)).await.into_parts();
    match to_bytes(body, usize::MAX).await {
        Ok(bytes) => Response::from_parts(parts, bytes.to_vec()),
        Err(_) => {
            let mut failed = Response::new(Vec::new());
            *failed.status_mut() = StatusCode::INTERNAL_SERVER_ERROR;
            failed
        }
    }
}
