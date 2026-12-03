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
    prefs::{Lang, Theme, prefs},
};

const REPO: &str = "https://github.com/Vladimir-Pirotskiy/life-game";

#[page]
async fn settings(cx: &Cx) -> Result<impl View> {
    let _user = require_user(cx)?;
    let prefs = prefs(cx);
    let lang = prefs.lang;
    let signed_in_with_clerk = state(cx).config.clerk.is_some();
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
