use topcoat::{
    Result,
    context::Cx,
    router::{page, segment},
    view::{View, view},
};

use crate::prefs::prefs;

segment!(rename = "sign-in");

#[page]
async fn sign_in(cx: &Cx) -> Result<impl View> {
    let lang = prefs(cx).lang;
    let configured = super::state(cx).config.clerk.is_some();
    Ok(view! {
        <main class="mx-auto flex min-h-dvh max-w-md flex-col items-center justify-center gap-8 px-6 py-12">
            <div class="text-center">
                <h1 class="font-serif text-5xl font-medium tracking-tight">"Life"</h1>
                <p class="mt-3 text-lg text-pretty text-muted-foreground">
                    (lang.s(
                        "Пиши, что сделал за день. Игра разберёт запись и начислит опыт.",
                        "Write what you did today. The game reads the entry and awards XP.",
                    ))
                </p>
            </div>
            if configured {
                <div data-clerk="sign-in" class="min-h-80 w-full"></div>
                <noscript>
                    <p class="text-center text-muted-foreground">
                        (lang.s("Для входа нужен JavaScript.", "Signing in needs JavaScript."))
                    </p>
                </noscript>
            } else {
                <p class="text-center text-muted-foreground">
                    (lang.s("Вход не настроен: игра запущена в режиме разработки.", "Sign-in is not configured: the game runs in development mode."))
                    " "
                    <a class="font-medium text-foreground underline underline-offset-4" href="/app">(lang.s("Открыть игру", "Open the game"))</a>
                </p>
            }
        </main>
    })
}
