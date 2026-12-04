//! Pages. The module tree is the URL tree: this file is `/`, `routes/app.rs` is `/app`.

mod app;
mod auth;
pub mod mcp;
mod sign_in;

use topcoat::{
    Result,
    asset::{Asset, AssetBundle, RouterBuilderAssetExt, asset},
    context::{Cx, app_context},
    cookie::RouterBuilderCookieExt,
    font::{Font, fontsource::fontsource_font},
    router::{
        OriginPolicy, Router, RouterBuilderDiscoverExt, Slot,
        error::{SeeOther, see_other},
        layout, module_router, route,
    },
    tailwind,
    view::{View, view},
};

use crate::{State, prefs::prefs};

/// Body text. Served from our own origin, so the first paint needs no third-party request.
const GOLOS_TEXT: Font = fontsource_font!(
    GOLOS_TEXT,
    weight: [400, 500, 600],
    style: Normal,
    subset: [Latin, Cyrillic],
    host: Asset,
);

/// Headings.
const LITERATA: Font = fontsource_font!(
    LITERATA,
    weight: [500, 600],
    style: Normal,
    subset: [Latin, Cyrillic],
    host: Asset,
);

/// The browser side, built from `web/app.ts` with `bun run build:ui`.
const APP_JS: Asset = asset!("assets/app.js");

pub fn router(state: State, assets: AssetBundle) -> Router {
    module_router!()
        .discover()
        // Claude calls the MCP endpoint from its own servers; the key, not the origin, decides there.
        .origin_policy(OriginPolicy::new().exempt_paths(["/mcp"]))
        .app_context(state)
        .cookies()
        .assets(assets)
        .build()
}

pub fn state(cx: &Cx) -> &State {
    app_context::<State>(cx)
}

#[layout]
async fn root(cx: &Cx, slot: Slot<'_>) -> Result<impl View> {
    let prefs = prefs(cx);
    let clerk = state(cx).config.clerk.as_ref();
    Ok(view! {
        <!DOCTYPE html>
        <html lang=(prefs.lang.code()) class=(prefs.theme.code())>
            <head>
                <meta charset="utf-8">
                <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
                <meta name="color-scheme" content="light dark">
                <title>"Life"</title>
                <link rel="stylesheet" href=(tailwind::stylesheet!())>
                topcoat::font::link(font: GOLOS_TEXT)
                topcoat::font::link(font: LITERATA)
                if let Some(clerk) = clerk {
                    <script defer="" crossorigin="anonymous" src=(clerk.script_src("@clerk/ui@1/dist/ui.browser.js"))></script>
                    <script
                        defer=""
                        crossorigin="anonymous"
                        data-clerk-publishable-key=(clerk.publishable_key.as_str())
                        src=(clerk.script_src("@clerk/clerk-js@6/dist/clerk.browser.js"))
                    ></script>
                }
                <script type="module" src=(APP_JS)></script>
                topcoat::dev::script()
            </head>
            <body>(slot)</body>
        </html>
    })
}

/// The game lives under `/app`; the bare address leads there.
#[route(GET)]
async fn index() -> Result<SeeOther> {
    Ok(see_other("/app"))
}

/// Cloud Run and other hosts ask this to learn the server is up.
#[route(GET "/healthz")]
async fn healthz() -> Result<&'static str> {
    Ok("ok")
}
