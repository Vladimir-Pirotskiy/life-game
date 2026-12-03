use topcoat::{
    Result,
    context::Cx,
    router::page,
    view::{View, view},
};

use crate::prefs::prefs;

/// Where a request with a missing or expired session lands. The script asks Clerk for a fresh
/// session cookie and returns to the page named in `next`, or goes to sign-in.
#[page]
async fn refresh(cx: &Cx) -> Result<impl View> {
    let lang = prefs(cx).lang;
    Ok(view! {
        <main data-clerk="refresh" class="mx-auto flex min-h-dvh max-w-md flex-col items-center justify-center gap-4 px-6 text-center">
            <p data-wait="" class="text-muted-foreground">(lang.s("Проверяю вход…", "Checking your session…"))</p>
            <div data-failed="" hidden="" class="flex flex-col items-center gap-4">
                <p class="text-pretty">
                    (lang.s(
                        "Не получилось подтвердить вход. Выйди и войди заново.",
                        "Could not confirm your session. Sign out and sign in again.",
                    ))
                </p>
                <button type="button" data-sign-out="" class="btn">(lang.s("Выйти", "Sign out"))</button>
            </div>
            <noscript>
                <p>(lang.s("Для входа нужен JavaScript.", "Signing in needs JavaScript."))</p>
            </noscript>
        </main>
    })
}
