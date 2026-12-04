//! `/app`: the Today screen, and the shell around every game screen.

mod progress;
mod settings;

use chrono::Utc;
use serde::Deserialize;
use topcoat::{
    Result,
    context::Cx,
    router::{
        Slot,
        content::Form,
        error::{SeeOther, see_other},
        layout, page, request, route,
    },
    view::{View, view},
};

use super::state;
use crate::{
    agent,
    auth::require_user,
    core::{
        Sphere, XP_DAY_QUEST, XP_JOB_QUEST,
        stats::{Job, Stats},
    },
    db,
    prefs::{Lang, prefs},
    ui,
};

#[layout]
async fn shell(cx: &Cx, slot: Slot<'_>) -> Result<impl View> {
    let lang = prefs(cx).lang;
    let path = request::uri(cx).path().trim_end_matches('/').to_owned();
    let items = [
        ("/app", lang.s("Сегодня", "Today")),
        ("/app/progress", lang.s("Прогресс", "Progress")),
        ("/app/settings", lang.s("Настройки", "Settings")),
    ];
    Ok(view! {
        <div class="mx-auto grid min-h-dvh max-w-[1440px] lg:grid-cols-[220px_minmax(0,1fr)]">
            <aside class="sticky top-0 hidden h-dvh flex-col border-r px-5 py-7 lg:flex">
                <a href="/app" class="px-3 font-serif text-[28px] leading-none font-semibold tracking-tight">"Life"</a>
                <nav class="mt-7 flex flex-1 flex-col gap-1" aria-label=(lang.s("Разделы", "Sections"))>
                    for (i, (href, label)) in items.into_iter().enumerate() {
                        <a
                            href=(href)
                            class=(if i == 2 { "nav-link mt-auto" } else { "nav-link" })
                            if path == href { aria-current="page" }
                        >(label)</a>
                    }
                </nav>
            </aside>
            <div class="min-w-0 pb-[calc(3.5rem+env(safe-area-inset-bottom))] lg:pb-0">(slot)</div>
            <nav
                class="fixed inset-x-0 bottom-0 z-20 grid grid-cols-3 border-t bg-background pb-[env(safe-area-inset-bottom)] lg:hidden"
                aria-label=(lang.s("Разделы", "Sections"))
            >
                for (href, label) in items {
                    <a href=(href) class="tab-link" if path == href { aria-current="page" }>(label)</a>
                }
            </nav>
        </div>
    })
}

/// XP in one sphere that takes its corner of the balance pentagon all the way out.
const BALANCE_FULL: i64 = 40;

#[page]
async fn today(cx: &Cx) -> Result<impl View> {
    let user = require_user(cx)?;
    let prefs = prefs(cx);
    let lang = prefs.lang;
    let day = prefs.today();
    let pool = &state(cx).db;
    let (entries, aggs) = tokio::try_join!(db::day_entries(pool, &user.id, day), db::aggregates(pool, &user.id))?;
    let stats = Stats::new(aggs);

    let level = stats.level();
    let now = stats.day(day);
    let job = stats.job(day);
    let last_id = entries.last().map(|entry| entry.id);
    let agent_on = agent::credential(cx).is_some();
    let fresh = Utc::now() - chrono::Duration::seconds(6);
    let chips = match lang {
        Lang::Ru => ["скакалка 10 мин", "медитация 10 мин", "записал расходы", "откликнулся на вакансию"],
        Lang::En => ["jump rope 10 min", "meditation 10 min", "logged expenses", "applied for a job"],
    };

    Ok(view! {
        <div class="grid xl:grid-cols-[minmax(0,1fr)_368px]">
            <main class="mx-auto w-full max-w-[692px] px-5 pt-8 pb-10 sm:px-8 lg:pt-11">
                <header>
                    <h1 class="font-serif text-[34px] leading-[1.1] font-semibold tracking-tight text-balance sm:text-[42px]">
                        (prefs.greeting())
                    </h1>
                    <p class="mt-1.5 text-[15px] text-muted-foreground">(lang.date_long(day))</p>
                    <div class="mt-5 flex items-center gap-3 text-sm">
                        <b class="font-semibold whitespace-nowrap">(lang.s("Уровень", "Level")) " " (level.level)</b>
                        <div
                            class="h-1.5 flex-1 overflow-hidden rounded-full bg-track"
                            role="progressbar"
                            aria-label=(lang.s("Опыт до следующего уровня", "XP to the next level"))
                            aria-valuemin="0"
                            aria-valuemax=(level.need)
                            aria-valuenow=(level.into)
                        >
                            <div class="h-full rounded-full bg-accent" style=(format!("width:{}%", level.percent()))></div>
                        </div>
                        <span class="whitespace-nowrap text-muted-foreground tabular-nums">(level.into) " / " (level.need) " XP"</span>
                    </div>
                </header>

                <section class="card mt-7 px-5 py-5 sm:px-6" aria-labelledby="quest-title">
                    <div class="flex items-baseline justify-between gap-4">
                        <h2 id="quest-title" class="h2">(lang.s("Квест дня", "Quest of the day"))</h2>
                        <b class="text-sm font-semibold whitespace-nowrap text-accent">"+" (XP_DAY_QUEST) " XP"</b>
                    </div>
                    <ul class="mt-3 flex flex-col gap-2.5">
                        step(done: now.rope, label: lang.s("Скакалка", "Jump rope"))
                        step(done: now.med, label: lang.s("Медитация 5–10 минут", "Meditation, 5–10 minutes"))
                    </ul>
                    <p class="note mt-3.5">
                        if now.quest_done() {
                            (lang.s("Квест закрыт. Бонус начислен.", "Quest complete. Bonus awarded."))
                        } else {
                            (lang.s("Оба шага закрывают квест", "Both steps complete the quest"))
                        }
                    </p>
                </section>

                <form method="post" action="/app/entries" class="mt-6 flex items-center gap-2 rounded-full border bg-card py-1.5 pr-1.5 pl-5 shadow-sm focus-within:border-foreground">
                    <label for="entry" class="sr-only">(lang.s("Что ты сделал?", "What did you do?"))</label>
                    <input
                        id="entry"
                        name="text"
                        type="text"
                        required=""
                        maxlength="600"
                        autocomplete="off"
                        enterkeyhint="send"
                        placeholder=(lang.s("Что ты сделал? Например: попрыгал 12 минут", "What did you do? For example: jumped rope 12 min"))
                        class="min-h-11 min-w-0 flex-1 bg-transparent text-[17px] outline-none placeholder:text-muted-foreground"
                    >
                    <button class="grid size-11 shrink-0 cursor-pointer place-items-center rounded-full bg-primary text-primary-foreground" aria-label=(lang.s("Записать", "Record"))>
                        <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                            <path d="M10 16V4M4.5 9.5 10 4l5.5 5.5"></path>
                        </svg>
                    </button>
                </form>
                <form method="post" action="/app/entries" class="mt-3 flex flex-wrap gap-2" aria-label=(lang.s("Быстрые записи", "Quick entries"))>
                    for chip in chips {
                        <button name="text" value=(chip) class="chip">(chip)</button>
                    }
                </form>

                <section class="mt-8" aria-labelledby="feed-title">
                    <h2 id="feed-title" class="sr-only">(lang.s("Записи за сегодня", "Today's entries"))</h2>
                    if entries.is_empty() {
                        <p class="text-pretty text-muted-foreground">
                            (lang.s(
                                "Сегодня записей нет. Напиши одной строкой, что сделал, — игра сама разберёт, к какой сфере это относится.",
                                "No entries today. Write what you did in one line and the game will work out which sphere it belongs to.",
                            ))
                        </p>
                    }
                    <ol class="flex flex-col gap-6" reversed="">
                        for entry in entries.iter().rev() {
                            <li class=(if entry.at > fresh { "is-new" } else { "" })>
                                <p class="ml-auto w-fit max-w-[85%] rounded-[20px] rounded-br-md bg-track px-4 py-2 text-[17px] text-pretty break-words">
                                    (entry.text.as_str())
                                    " "
                                    <time class="text-[13px] whitespace-nowrap text-muted-foreground">(prefs.clock(entry.at))</time>
                                </p>
                                match entry.sphere {
                                    Some(sphere) => {
                                        <div class="mt-2 flex flex-wrap items-center gap-x-2.5 gap-y-1 text-[17px]">
                                            <span class="dot" style=(format!("background:{}", sphere.css_var()))></span>
                                            <b class="font-semibold">
                                                (entry.label.as_deref().unwrap_or(lang.action(&entry.action)))
                                                if let Some(minutes) = entry.minutes {
                                                    " · " (minutes) " " (lang.s("мин", "min"))
                                                }
                                            </b>
                                            <span class="text-muted-foreground">(lang.sphere(sphere))</span>
                                            if entry.xp > 0 {
                                                <b class="font-semibold tabular-nums">"+" (entry.xp) " XP"</b>
                                            } else if entry.xp < 0 {
                                                <b class="font-semibold tabular-nums">"−" (-entry.xp) " XP"</b>
                                            } else {
                                                <span class="text-muted-foreground">(lang.s("без XP", "no XP"))</span>
                                            }
                                            if Some(entry.id) == last_id {
                                                undo(id: entry.id, label: lang.s("Отменить", "Undo"))
                                            }
                                        </div>
                                    },
                                    None => {
                                        <form method="post" action="/app/entries/sphere" class="mt-2.5">
                                            <input type="hidden" name="id" value=(entry.id)>
                                            <p class="text-[15px] text-muted-foreground">
                                                (lang.s("Не понял запись. К какой сфере её отнести?", "Not sure about this one. Which sphere is it?"))
                                            </p>
                                            <div class="mt-2 flex flex-wrap gap-2">
                                                if agent_on {
                                                    <button formaction="/app/entries/agent" class="chip chip-agent">
                                                        (lang.s("Пусть разберёт агент", "Let the agent sort it"))
                                                    </button>
                                                }
                                                for sphere in Sphere::ALL {
                                                    <button name="sphere" value=(sphere.code()) class="chip gap-2">
                                                        <span class="dot" style=(format!("background:{}", sphere.css_var()))></span>
                                                        (lang.sphere(sphere))
                                                    </button>
                                                }
                                            </div>
                                        </form>
                                        if Some(entry.id) == last_id {
                                            <div class="mt-2">undo(id: entry.id, label: lang.s("Отменить", "Undo"))</div>
                                        }
                                    },
                                }
                            </li>
                        }
                    </ol>
                </section>
            </main>

            <aside class="flex flex-col gap-7 border-t px-5 py-8 sm:px-8 xl:sticky xl:top-0 xl:h-dvh xl:overflow-y-auto xl:border-t-0 xl:border-l xl:px-6 xl:py-11">
                <section aria-labelledby="balance-title">
                    <h2 id="balance-title" class="h2">(lang.s("Баланс сегодня", "Balance today"))</h2>
                    balance(lang: lang, xp: now.sphere_xp())
                    <p class="note text-pretty">
                        (now.spheres()) (lang.s(" из 5 сфер", " of 5 spheres"))
                        if now.full() {
                            " · " (lang.s("ровный день", "a balanced day"))
                        } else {
                            " · " (lang.s("пока пусто: ", "still empty: "))
                            (Sphere::ALL
                                .into_iter()
                                .filter(|sphere| now.sphere_xp()[sphere.index()] <= 0)
                                .map(|sphere| lang.sphere(sphere).to_lowercase())
                                .collect::<Vec<_>>()
                                .join(", "))
                        }
                    </p>
                </section>

                <section class="border-t pt-6" aria-labelledby="days-title">
                    <h2 id="days-title" class="sr-only">(lang.s("Последние 14 дней", "Last 14 days"))</h2>
                    <ol class="grid grid-cols-[repeat(14,minmax(0,1fr))] gap-1.5">
                        for (date, d) in stats.window(day, 14) {
                            <li
                                class=(if d.entries > 0 { "aspect-square rounded-[5px] bg-foreground" } else { "aspect-square rounded-[5px] bg-track" })
                                title=(lang.date(date))
                            ></li>
                        }
                    </ol>
                    <p class="note mt-3">
                        (lang.s("Активных дней: ", "Active days: "))
                        (stats.active_days(day, 14))
                        (lang.s(" из последних 14", " of the last 14"))
                    </p>
                </section>

                <section class="border-t pt-6" aria-labelledby="job-title">
                    <h2 id="job-title" class="h2">(lang.s("Поиск работы", "Job search"))</h2>
                    <p class="note mt-0.5">(lang.s("Квест недели", "Quest of the week")) " · +" (XP_JOB_QUEST) " XP"</p>
                    job_steps(lang: lang, job: job)
                </section>
            </aside>
        </div>
    })
}

#[topcoat::view::component]
async fn step(done: bool, label: &str) -> Result<impl View> {
    Ok(view! {
        <li class="flex items-center gap-3 text-[17px]">
            <span class="check" if done { data-done="" }>
                <svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <path d="m2.5 6.5 2.5 2.5 4.5-5.5"></path>
                </svg>
            </span>
            <span class=(if done { "text-muted-foreground line-through" } else { "" })>(label)</span>
            <span class="sr-only">(if done { " ✓" } else { "" })</span>
        </li>
    })
}

#[topcoat::view::component]
async fn undo(id: i64, label: &str) -> Result<impl View> {
    Ok(view! {
        <form method="post" action="/app/entries/undo" class="inline-flex">
            <input type="hidden" name="id" value=(id)>
            <button class="cursor-pointer rounded-full px-2 py-1 text-[15px] text-muted-foreground underline decoration-border underline-offset-4 hover:text-foreground">
                (label)
            </button>
        </form>
    })
}

/// The four steps of the weekly job-search quest.
#[topcoat::view::component]
pub async fn job_steps(lang: Lang, job: Job) -> Result<impl View> {
    let done = job.steps();
    let applied = format!(
        "{} · {}/{}",
        lang.s("Пять откликов", "Five applications"),
        job.apply.min(Job::APPLY_GOAL),
        Job::APPLY_GOAL
    );
    Ok(view! {
        <ul class="mt-4 flex flex-col gap-2.5">
            step(done: done[0], label: lang.s("Обновить резюме", "Update the CV"))
            step(done: done[1], label: applied.as_str())
            step(done: done[2], label: lang.s("Час подготовки к интервью", "An hour of interview prep"))
            step(done: done[3], label: lang.s("Написать одному знакомому", "Write to one contact"))
        </ul>
        <p class="note mt-3.5">
            (job.done_steps()) (lang.s(" из 4 шагов на этой неделе", " of 4 steps this week"))
        </p>
    })
}

/// A number with a real minus sign, as the balance shows it.
fn signed(n: i64) -> String {
    if n < 0 { format!("−{}", -n) } else { n.to_string() }
}

/// The balance pentagon: one corner per sphere, pushed out by today's XP in it.
#[topcoat::view::component]
async fn balance(lang: Lang, xp: [i64; 5]) -> Result<impl View> {
    let (cx, cy, r) = (180.0, 132.0, 74.0);
    let ring = ui::corners(cx, cy, r, [1.0; 5]);
    let labels = ui::corners(cx, cy, r + 22.0, [1.0; 5]);
    let shape = ui::pentagon(cx, cy, r, xp.map(|v| ui::balance(v, BALANCE_FULL)));
    Ok(view! {
        <svg viewBox="0 0 360 262" class="mx-auto mt-2 block w-full max-w-[380px]" role="img" aria-label=(lang.s("Пятиугольник баланса", "Balance pentagon"))>
            <polygon points=(ui::pentagon(cx, cy, r, [1.0; 5])) fill="none" stroke="var(--border)" stroke-width="1.5"></polygon>
            <polygon points=(ui::pentagon(cx, cy, r, [0.5; 5])) fill="none" stroke="var(--border)" stroke-width="1"></polygon>
            <polygon points=(shape) fill="color-mix(in oklab, var(--accent) 20%, transparent)" stroke="var(--accent)" stroke-width="2" stroke-linejoin="round"></polygon>
            for sphere in Sphere::ALL {
                let i = sphere.index();
                let (x, y) = ring[i];
                let (lx, ly) = labels[i];
                // Top label sits above its corner; side labels grow away from the shape.
                let anchor = match i { 0 => "middle", 1 | 2 => "start", _ => "end" };
                let (lx, ly) = match i {
                    0 => (lx, ly - 18.0),
                    1 => (lx - 6.0, ly - 2.0),
                    2 => (lx - 30.0, ly + 14.0),
                    3 => (lx + 30.0, ly + 14.0),
                    _ => (lx + 6.0, ly - 2.0),
                };
                <circle cx=(format!("{x:.1}")) cy=(format!("{y:.1}")) r="4" fill=(if xp[i] > 0 { sphere.css_var() } else { "var(--border)" })></circle>
                <text x=(format!("{lx:.1}")) y=(format!("{ly:.1}")) text-anchor=(anchor) font-size="13" fill="var(--muted-foreground)">(lang.sphere(sphere))</text>
                <text x=(format!("{lx:.1}")) y=(format!("{:.1}", ly + 17.0)) text-anchor=(anchor) font-size="15" font-weight="600" fill="var(--foreground)">(signed(xp[i]))</text>
            }
        </svg>
    })
}

#[derive(Deserialize)]
struct Add {
    text: String,
}

#[route(POST "/app/entries")]
async fn add(cx: &Cx, Form(form): Form<Add>) -> Result<SeeOther> {
    let user = require_user(cx)?;
    let day = prefs(cx).today();
    let pool = &state(cx).db;
    for part in agent::read_entry(cx, &form.text).await {
        db::add(pool, &user.id, day, None, &part).await?;
    }
    Ok(see_other("/app"))
}

#[derive(Deserialize)]
struct Ask {
    id: i64,
}

/// The agent reads an entry that is still waiting for a sphere and puts its deeds in its place.
#[route(POST "/app/entries/agent")]
async fn ask_agent(cx: &Cx, Form(form): Form<Ask>) -> Result<SeeOther> {
    let user = require_user(cx)?;
    let pool = &state(cx).db;
    if let (Some((_, _, text)), Some(credential)) = (db::unsorted(pool, &user.id, form.id).await?, agent::credential(cx)) {
        match agent::read(&text, &state(cx).config.agent_model, credential).await {
            Ok(parts) => db::replace(pool, &user.id, form.id, &parts).await?,
            Err(problem) => eprintln!("life: {problem}"),
        }
    }
    Ok(see_other("/app"))
}

#[derive(Deserialize)]
struct Assign {
    id: i64,
    sphere: String,
}

#[route(POST "/app/entries/sphere")]
async fn assign(cx: &Cx, Form(form): Form<Assign>) -> Result<SeeOther> {
    let user = require_user(cx)?;
    if let Some(sphere) = Sphere::from_code(&form.sphere) {
        db::assign(&state(cx).db, &user.id, form.id, sphere).await?;
    }
    Ok(see_other("/app"))
}

#[derive(Deserialize)]
struct Undo {
    id: i64,
}

#[route(POST "/app/entries/undo")]
async fn undo_entry(cx: &Cx, Form(form): Form<Undo>) -> Result<SeeOther> {
    let user = require_user(cx)?;
    db::undo(&state(cx).db, &user.id, form.id, prefs(cx).today()).await?;
    Ok(see_other("/app"))
}
