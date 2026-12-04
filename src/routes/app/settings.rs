//! `/app/settings`: language, theme, account and how to support the project.

use serde::Deserialize;
use topcoat::{
    Result,
    context::Cx,
    cookie::{Cookie, Cookies, cookies},
    router::{
        content::Form,
        error::{SeeOther, see_other},
        page, route,
    },
    view::{View, view},
};

use super::state;
use crate::{
    auth::require_user,
    db,
    prefs::{Lang, Theme, prefs},
    routes::mcp::{key_hash, new_key},
};

const REPO: &str = "https://github.com/Vladimir-Pirotskiy/life-game";

#[page]
async fn settings(cx: &Cx) -> Result<impl View> {
    let user = require_user(cx)?;
    let prefs = prefs(cx);
    let lang = prefs.lang;
    let signed_in_with_clerk = state(cx).config.clerk.is_some();
    let claude = db::claude_token(&state(cx).db, &user.id).await?;
    Ok(view! {
        <main class="mx-auto w-full max-w-[692px] px-5 pt-8 pb-12 sm:px-8 lg:pt-11">
            <h1 class="font-serif text-[34px] leading-[1.1] font-semibold tracking-tight sm:text-[42px]">(lang.s("Настройки", "Settings"))</h1>

            <form method="post" action="/app/settings" data-autosubmit="" class="mt-8 flex flex-col">
                <div class="flex flex-wrap items-center justify-between gap-x-6 gap-y-3 border-b py-5">
                    <h2 id="lang-label" class="text-[17px] font-semibold">(lang.s("Язык", "Language"))</h2>
                    <ui-segmented-control class="seg" name="lang" aria-labelledby="lang-label" default-value=(lang.code())>
                        <ui-segmented-control-indicator></ui-segmented-control-indicator>
                        <ui-segmented-control-item value="ru">"Русский"</ui-segmented-control-item>
                        <ui-segmented-control-item value="en">"English"</ui-segmented-control-item>
                    </ui-segmented-control>
                </div>
                <div class="flex flex-wrap items-center justify-between gap-x-6 gap-y-3 border-b py-5">
                    <h2 id="theme-label" class="text-[17px] font-semibold">(lang.s("Тема", "Theme"))</h2>
                    <ui-segmented-control class="seg" name="theme" aria-labelledby="theme-label" default-value=(prefs.theme.code())>
                        <ui-segmented-control-indicator></ui-segmented-control-indicator>
                        <ui-segmented-control-item value="system">(lang.s("Как в системе", "System"))</ui-segmented-control-item>
                        <ui-segmented-control-item value="light">(lang.s("Светлая", "Light"))</ui-segmented-control-item>
                        <ui-segmented-control-item value="dark">(lang.s("Тёмная", "Dark"))</ui-segmented-control-item>
                    </ui-segmented-control>
                </div>
            </form>

            <section class="flex flex-wrap items-center justify-between gap-x-6 gap-y-3 border-b py-5">
                <div>
                    <h2 class="text-[17px] font-semibold">(lang.s("Аккаунт", "Account"))</h2>
                    <p class="note mt-0.5">
                        (lang.s("Часовой пояс: ", "Time zone: ")) (prefs.tz.name())
                    </p>
                </div>
                if signed_in_with_clerk {
                    <div class="flex items-center gap-3">
                        <div data-clerk="user-button"></div>
                        <button type="button" data-sign-out="" class="btn">(lang.s("Выйти", "Sign out"))</button>
                    </div>
                } else {
                    <p class="note">(lang.s("Режим разработки: вход отключён", "Development mode: sign-in is off"))</p>
                }
            </section>

            <section class="border-b py-6" aria-labelledby="claude-title">
                <h2 id="claude-title" class="text-[17px] font-semibold">"Claude"</h2>
                <p class="mt-1 max-w-prose text-pretty text-muted-foreground">
                    (lang.s(
                        "Подключи игру к Claude как MCP-коннектор: Claude сможет записывать, что вы сделали вместе, и смотреть твой день.",
                        "Connect the game to Claude as an MCP connector: Claude can record what you did together and look at your day.",
                    ))
                </p>
                match claude {
                    Some((made, used)) => {
                        <p class="note mt-3">
                            (lang.s("Ссылка создана ", "Link made ")) (lang.date(made.with_timezone(&prefs.tz).date_naive()))
                            " · "
                            match used {
                                Some(used) => { (lang.s("последний вызов ", "last used ")) (lang.date(used.with_timezone(&prefs.tz).date_naive())) " " (prefs.clock(used)) },
                                None => { (lang.s("Claude ещё не обращался", "not used yet")) },
                            }
                        </p>
                        <div class="mt-4 flex flex-wrap gap-2">
                            <form method="post" action="/app/settings/claude"><button class="btn">(lang.s("Новая ссылка", "New link"))</button></form>
                            <form method="post" action="/app/settings/claude/off"><button class="btn">(lang.s("Отключить", "Disconnect"))</button></form>
                        </div>
                    },
                    None => {
                        <form method="post" action="/app/settings/claude" class="mt-4">
                            <button class="btn">(lang.s("Подключить Claude", "Connect Claude"))</button>
                        </form>
                    },
                }
            </section>

            <section class="py-6">
                <h2 class="h2">(lang.s("Поддержать", "Support"))</h2>
                <p class="mt-2 max-w-prose text-[17px] text-pretty">
                    (lang.s(
                        "Игра бесплатная и открытая целиком. Платных функций нет: проект живёт на донаты. Способы поддержать появятся здесь, когда будут заведены аккаунты.",
                        "The whole game is free and open. There are no paid features: the project runs on donations. Ways to support it will appear here once the accounts exist.",
                    ))
                </p>
                <div class="mt-4 flex flex-wrap gap-2">
                    <a class="btn" href=(REPO) rel="noopener">(lang.s("Исходный код на GitHub", "Source code on GitHub"))</a>
                    <a class="btn" href=(format!("{REPO}/issues/new")) rel="noopener">(lang.s("Написать о проблеме или идее", "Report a problem or an idea"))</a>
                </div>
                <p class="note mt-4">(lang.s("Лицензия AGPL-3.0", "AGPL-3.0 licence"))</p>
            </section>
        </main>
    })
}

#[derive(Deserialize)]
struct Save {
    lang: Option<String>,
    theme: Option<String>,
}

#[route(POST)]
async fn save(cx: &Cx, Form(form): Form<Save>) -> Result<SeeOther> {
    let _user = require_user(cx)?;
    let jar = cookies(cx);
    // Only known values reach the cookie; anything else is ignored.
    if let Some(lang) = form.lang.as_deref().and_then(Lang::from_code) {
        jar.add(Cookie::build(("lang", lang.code())).path("/").same_site(topcoat::cookie::SameSite::Lax).permanent().build());
    }
    if let Some(theme) = form.theme.as_deref().and_then(Theme::from_code) {
        jar.add(Cookie::build(("theme", theme.code())).path("/").same_site(topcoat::cookie::SameSite::Lax).permanent().build());
    }
    Ok(see_other("/app/settings"))
}

/// The address Claude should call: this server's own, as the request reached it.
fn mcp_url(cx: &Cx) -> String {
    let headers = topcoat::router::request::headers(cx);
    let host = headers
        .get("x-forwarded-host")
        .or_else(|| headers.get("host"))
        .and_then(|value| value.to_str().ok())
        .unwrap_or("localhost:3000");
    let local = host.starts_with("localhost") || host.starts_with("127.0.0.1");
    format!("{}://{host}/mcp", if local { "http" } else { "https" })
}

/// Makes a new key, replacing the old one, and shows it once with the two ways to connect.
#[page(POST "/app/settings/claude")]
async fn connect_claude(cx: &Cx) -> Result<impl View> {
    let user = require_user(cx)?;
    let prefs = prefs(cx);
    let lang = prefs.lang;
    let key = new_key();
    db::set_claude_token(&state(cx).db, &user.id, &key_hash(&key), prefs.tz.name(), lang.code()).await?;
    let url = mcp_url(cx);
    let code_command = format!("claude mcp add --transport http --scope user life {url} --header \"Authorization: Bearer {key}\"");
    let app_url = format!("{url}?key={key}");
    Ok(view! {
        <main class="mx-auto w-full max-w-[692px] px-5 pt-8 pb-12 sm:px-8 lg:pt-11">
            <h1 class="font-serif text-[34px] leading-[1.1] font-semibold tracking-tight sm:text-[42px]">(lang.s("Подключить Claude", "Connect Claude"))</h1>
            <p class="mt-3 max-w-prose text-[17px] text-pretty">
                (lang.s(
                    "Ссылка показывается один раз. Она даёт доступ к твоей игре, поэтому не публикуй её. Старая ссылка больше не работает.",
                    "The link is shown once. It gives access to your game, so do not share it. The previous link no longer works.",
                ))
            </p>

            <section class="mt-8 border-t pt-6">
                <h2 class="text-[17px] font-semibold">"Claude Code"</h2>
                <p class="note mt-1">(lang.s("Выполни в терминале:", "Run in a terminal:"))</p>
                <pre class="mt-3 overflow-x-auto rounded-2xl border bg-card p-4 text-[13px] leading-relaxed whitespace-pre-wrap break-all select-all"><code>(code_command)</code></pre>
            </section>

            <section class="mt-6 border-t pt-6">
                <h2 class="text-[17px] font-semibold">(lang.s("Приложение Claude и claude.ai", "The Claude app and claude.ai"))</h2>
                <p class="note mt-1">
                    (lang.s(
                        "Настройки → Коннекторы → Добавить свой коннектор. Название: Life. Адрес:",
                        "Settings → Connectors → Add custom connector. Name: Life. URL:",
                    ))
                </p>
                <pre class="mt-3 overflow-x-auto rounded-2xl border bg-card p-4 text-[13px] leading-relaxed whitespace-pre-wrap break-all select-all"><code>(app_url)</code></pre>
            </section>

            <p class="mt-6 max-w-prose text-pretty text-muted-foreground">
                (lang.s(
                    "Дальше просто скажи Claude: «запиши в Life, что я закрыл задачу» или «что у меня сегодня в Life».",
                    "Then just tell Claude: \"record in Life that I closed the task\" or \"what is my day in Life\".",
                ))
            </p>
            <a class="btn mt-6" href="/app/settings">(lang.s("Готово", "Done"))</a>
        </main>
    })
}

#[route(POST "/app/settings/claude/off")]
async fn disconnect_claude(cx: &Cx) -> Result<SeeOther> {
    let user = require_user(cx)?;
    db::drop_claude_token(&state(cx).db, &user.id).await?;
    Ok(see_other("/app/settings"))
}
