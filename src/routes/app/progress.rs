//! `/app/progress`: the same entries, seen over weeks.

use chrono::{Datelike, Days, NaiveDate};
use topcoat::{
    Result,
    context::Cx,
    router::page,
    view::{View, component, view},
};

use super::{job_steps, state};
use crate::{
    auth::require_user,
    core::{
        Sphere,
        stats::{Day, Stats, week_start},
    },
    db,
    prefs::{Lang, prefs},
    ui,
};

/// Weeks on the calendar and in the week shapes, the current one included.
const WEEKS: u64 = 5;
/// Days in the XP chart.
const CHART_DAYS: u64 = 28;

#[page]
async fn progress(cx: &Cx) -> Result<impl View> {
    let user = require_user(cx)?;
    let prefs = prefs(cx);
    let lang = prefs.lang;
    let today = prefs.today();
    let stats = Stats::new(db::aggregates(&state(cx).db, &user.id).await?);

    let level = stats.level();
    let active = stats.active_days(today, 14);
    let week_xp = stats.week_xp(today);
    let first_monday = week_start(today) - Days::new(7 * (WEEKS - 1));
    let weeks: Vec<NaiveDate> = (0..WEEKS).map(|w| first_monday + Days::new(7 * w)).collect();

    let now7 = stats.sphere_xp(today, 7);
    let before7 = stats.sphere_xp(today - Days::new(7), 7);
    let days7 = stats.sphere_days(today, 7);
    let top7 = now7.iter().copied().max().unwrap_or(0).max(1);
    // The sphere touched on the fewest of the last seven days, when it is clearly behind.
    let lagging = Sphere::ALL
        .into_iter()
        .min_by_key(|sphere| days7[sphere.index()])
        .filter(|sphere| days7[sphere.index()] <= 2 && days7.iter().any(|days| *days >= 4));

    // XP per sphere for each week on screen; the strongest sphere sets the scale of the shapes.
    let shapes: Vec<[i64; 5]> = weeks.iter().map(|monday| stats.sphere_xp(*monday + Days::new(6), 7)).collect();
    let shape_top = shapes.iter().flatten().copied().max().unwrap_or(0).max(1);

    Ok(view! {
        <main class="mx-auto w-full max-w-[1060px] px-5 pt-8 pb-12 sm:px-8 lg:pt-11">
            <h1 class="font-serif text-[34px] leading-[1.1] font-semibold tracking-tight sm:text-[42px]">(lang.s("Прогресс", "Progress"))</h1>

            if stats.is_empty() {
                <p class="mt-4 max-w-prose text-lg text-pretty text-muted-foreground">
                    (lang.s(
                        "Здесь появятся календарь, сферы и график опыта. Им нужна хотя бы одна запись.",
                        "The calendar, spheres and XP chart will appear here. They need at least one entry.",
                    ))
                </p>
                <a href="/app" class="btn btn-primary mt-6">(lang.s("Сделать первую запись", "Make the first entry"))</a>
            } else {
                <div class="mt-7 grid grid-cols-2 gap-3 lg:grid-cols-4">
                    <section class="flex items-center justify-between gap-3 rounded-3xl bg-primary px-5 py-5 text-primary-foreground">
                        <div>
                            <h2 class="text-sm opacity-80">(lang.s("уровень", "level"))</h2>
                            <p class="mt-1 font-serif text-5xl leading-none font-semibold tabular-nums">(level.level)</p>
                            <p class="mt-2 text-[13px] opacity-80">
                                (lang.s("до уровня ", "to level ")) (level.level + 1) " · " (level.to_next()) " XP"
                            </p>
                        </div>
                        <svg width="68" height="68" viewBox="0 0 68 68" class="hidden shrink-0 sm:block" aria-hidden="true">
                            <circle cx="34" cy="34" r="28" fill="none" stroke="currentColor" stroke-opacity="0.22" stroke-width="7"></circle>
                            <circle
                                cx="34" cy="34" r="28" fill="none" stroke="var(--accent)" stroke-width="7" stroke-linecap="round"
                                pathLength="100"
                                stroke-dasharray=(format!("{} 100", level.percent().max(1)))
                                transform="rotate(-90 34 34)"
                            ></circle>
                        </svg>
                    </section>
                    <section class="card px-5 py-5 shadow-none">
                        <h2 class="note">(lang.s("XP всего", "XP in total"))</h2>
                        <p class="mt-1 font-serif text-5xl leading-none font-semibold tabular-nums">(stats.total_xp())</p>
                        <p class="mt-2 text-[13px] font-semibold text-accent">"+" (week_xp) " XP " (lang.s("за эту неделю", "this week"))</p>
                    </section>
                    <section class="card px-5 py-5 shadow-none">
                        <h2 class="note">(lang.s("активных дней из 14", "active days of 14"))</h2>
                        <p class="mt-1 font-serif text-5xl leading-none font-semibold tabular-nums">(active)</p>
                        <div class="mt-3 grid grid-cols-[repeat(14,minmax(0,1fr))] gap-[3px]" aria-hidden="true">
                            for (_, day) in stats.window(today, 14) {
                                <span class=(if day.entries > 0 { "h-2.5 rounded-[3px] bg-accent" } else { "h-2.5 rounded-[3px] bg-track" })></span>
                            }
                        </div>
                    </section>
                    <section class="card px-5 py-5 shadow-none">
                        <h2 class="note">(lang.s("дней со всеми пятью сферами", "days with all five spheres"))</h2>
                        <p class="mt-1 font-serif text-5xl leading-none font-semibold tabular-nums">(stats.full_days())</p>
                        if let Some((date, xp)) = stats.best_day() {
                            <p class="mt-2 text-[13px] text-muted-foreground">
                                (lang.s("лучший день: ", "best day: ")) (lang.date(date)) ", " (xp) " XP"
                            </p>
                        }
                    </section>
                </div>

                <div class="mt-11 grid gap-x-12 gap-y-11 lg:grid-cols-2">
                    <section aria-labelledby="cal-title">
                        <h2 id="cal-title" class="h2">(lang.s("Календарь", "Calendar"))</h2>
                        <p class="note mt-0.5 text-pretty">
                            (lang.s(
                                "Каждый день — кольцо из пяти сфер. Замкнутое кольцо — ровный день",
                                "Each day is a ring of five spheres. A closed ring is a balanced day",
                            ))
                        </p>
                        <div class="mt-4 grid max-w-[460px] grid-cols-7 gap-1.5">
                            for name in lang.weekdays() {
                                <span class="pb-1 text-center text-[13px] text-muted-foreground">(name)</span>
                            }
                            for monday in weeks.iter().copied() {
                                for offset in 0..7 {
                                    let date = monday + Days::new(offset);
                                    day_ring(lang: lang, date: date, day: stats.day(date), today: today)
                                }
                            }
                        </div>
                    </section>

                    <div class="flex flex-col gap-11">
                        <section aria-labelledby="sph-title">
                            <h2 id="sph-title" class="h2">(lang.s("Сферы за 7 дней", "Spheres over 7 days"))</h2>
                            <p class="note mt-0.5">(lang.s("По сравнению с прошлыми 7 днями", "Compared with the 7 days before"))</p>
                            <ul class="mt-3">
                                for sphere in Sphere::ALL {
                                    let i = sphere.index();
                                    <li class="grid grid-cols-[minmax(0,9.5rem)_minmax(0,1fr)_auto_3.5rem] items-center gap-3 border-b py-2.5 text-[15px] last:border-b-0">
                                        <span class="flex items-center gap-2.5 truncate">
                                            <span class="dot" style=(format!("background:{}", sphere.css_var()))></span>
                                            (lang.sphere(sphere))
                                        </span>
                                        <span class="h-1.5 overflow-hidden rounded-full bg-track">
                                            <span class="block h-full rounded-full" style=(format!("width:{}%;background:{}", now7[i] * 100 / top7, sphere.css_var()))></span>
                                        </span>
                                        <b class="font-semibold tabular-nums">(now7[i]) " XP"</b>
                                        <span class="text-right text-[13px] text-muted-foreground tabular-nums">(delta(lang, now7[i], before7[i]))</span>
                                    </li>
                                }
                            </ul>
                            if let Some(sphere) = lagging {
                                <p class="mt-3 text-[15px] text-pretty">
                                    (lang.sphere(sphere))
                                    (lang.s(" отстаёт: ", " is behind: "))
                                    (days7[sphere.index()]) " "
                                    (lang.plural(days7[sphere.index()] as i64, ["день", "дня", "дней"], ["day", "days"]))
                                    (lang.s(" из последних 7. Один маленький шаг в день выровняет форму.", " of the last 7. One small step a day will even the shape out."))
                                </p>
                            }
                        </section>

                        <section aria-labelledby="job-title">
                            <h2 id="job-title" class="h2">(lang.s("Поиск работы", "Job search"))</h2>
                            <p class="note mt-0.5">(lang.s("Шаги этой недели", "This week's steps"))</p>
                            job_steps(lang: lang, job: stats.job(today))
                        </section>
                    </div>
                </div>

                <section class="mt-11" aria-labelledby="xp-title">
                    <h2 id="xp-title" class="h2">(lang.s("XP по дням", "XP by day"))</h2>
                    <p class="note mt-0.5">(lang.s("Последние 28 дней, по сферам", "The last 28 days, by sphere"))</p>
                    xp_chart(lang: lang, days: stats.window(today, CHART_DAYS))
                    <ul class="mt-3 flex flex-wrap gap-x-5 gap-y-1.5 text-sm">
                        for sphere in Sphere::ALL {
                            <li class="flex items-center gap-2">
                                <span class="dot" style=(format!("background:{}", sphere.css_var()))></span>
                                (lang.sphere(sphere))
                            </li>
                        }
                    </ul>
                </section>

                <section class="mt-11" aria-labelledby="shape-title">
                    <h2 id="shape-title" class="h2">(lang.s("Форма недель", "Shape of the weeks"))</h2>
                    <p class="note mt-0.5">(lang.s("Чем ровнее пятиугольник, тем сбалансированнее неделя", "The more even the pentagon, the more balanced the week"))</p>
                    <ol class="mt-4 grid grid-cols-3 gap-x-4 gap-y-6 sm:grid-cols-5">
                        for (monday, xp) in weeks.iter().zip(&shapes) {
                            <li class="text-center">
                                week_shape(xp: *xp, top: shape_top)
                                <p class="note mt-1">
                                    if *monday == week_start(today) {
                                        (lang.s("эта неделя", "this week"))
                                    } else {
                                        (lang.week_range(*monday))
                                    }
                                </p>
                                <b class="text-[15px] font-semibold tabular-nums">(stats.week_xp(*monday)) " XP"</b>
                            </li>
                        }
                    </ol>
                </section>
            }
        </main>
    })
}

/// "+14%", "−60%", "так же", "новое" or a dash when both weeks are empty.
fn delta(lang: Lang, now: i64, before: i64) -> String {
    match (now, before) {
        (0, 0) => "—".to_owned(),
        (_, 0) => lang.s("новое", "new").to_owned(),
        (now, before) if now == before => lang.s("так же", "same").to_owned(),
        (now, before) => {
            let percent = (now - before) * 100 / before;
            if percent >= 0 { format!("+{percent}%") } else { format!("−{}%", -percent) }
        }
    }
}

/// One calendar day: five arcs, one per sphere, coloured when the sphere got something.
#[component]
async fn day_ring(lang: Lang, date: NaiveDate, day: Day, today: NaiveDate) -> Result<impl View> {
    let future = date > today;
    // The ring is split into five equal arcs with a small gap between them.
    let (gap, arc) = (5.0, 15.0);
    let label = if future {
        lang.date(date)
    } else {
        format!("{}: {} XP, {} {}", lang.date(date), day.total(), day.spheres(), lang.s("из 5 сфер", "of 5 spheres"))
    };
    Ok(view! {
        <div
            class=(if date == today { "relative aspect-square rounded-2xl bg-card outline-[1.5px] outline-foreground" } else { "relative aspect-square rounded-2xl bg-card" })
            title=(label.as_str())
        >
            if !future {
                <svg viewBox="0 0 48 48" class="absolute inset-0 size-full" aria-hidden="true">
                    for sphere in Sphere::ALL {
                        let on = day.sphere_xp()[sphere.index()] > 0;
                        <circle
                            cx="24" cy="24" r="17" fill="none" stroke-width="3.5" stroke-linecap="round" pathLength="100"
                            stroke=(if on { sphere.css_var() } else { "var(--track)" })
                            stroke-dasharray=(format!("{arc} {}", 100.0 - arc))
                            transform=(format!("rotate({} 24 24)", -90.0 + 72.0 * sphere.index() as f64 + gap))
                        ></circle>
                    }
                    if day.full() {
                        <circle cx="24" cy="24" r="11.5" fill="var(--foreground)"></circle>
                    }
                </svg>
            }
            <span class=(
                if future { "absolute inset-0 grid place-items-center text-[13px] text-muted-foreground" }
                else if day.full() { "absolute inset-0 grid place-items-center text-[13px] font-semibold text-background" }
                else { "absolute inset-0 grid place-items-center text-[13px] font-medium" }
            )>
                (date.day())
            </span>
        </div>
    })
}

/// Stacked bars: one per day, one segment per sphere, in the fixed sphere order.
#[component]
async fn xp_chart(lang: Lang, days: Vec<(NaiveDate, Day)>) -> Result<impl View> {
    let (width, height, left, bottom, top_pad) = (960.0, 240.0, 34.0, 26.0, 8.0);
    let plot_h = height - bottom - top_pad;
    // Bars show what each sphere kept after the day's minuses; the axis fits the tallest bar.
    let most = days.iter().map(|(_, day)| day.sphere_xp().iter().filter(|xp| **xp > 0).sum::<i64>()).max().unwrap_or(0);
    // Round the axis up to a step the eye can read.
    let step = match most {
        0..=100 => 50,
        101..=300 => 100,
        _ => 200,
    };
    let max = ((most + step - 1) / step).max(1) * step;
    let slot = (width - left) / days.len() as f64;
    let bar_w = (slot - 6.0).max(4.0);
    let y = move |xp: i64| top_pad + plot_h - plot_h * xp as f64 / max as f64;
    let last = days.len().saturating_sub(1);
    Ok(view! {
        // On a narrow screen the chart scrolls sideways; `rtl` makes it open on the newest days.
        <div class="mt-4 overflow-x-auto" dir="rtl">
            <svg dir="ltr" viewBox=(format!("0 0 {width} {height}")) class="block w-full min-w-[640px]" role="img" aria-label=(lang.s("Опыт по дням за 28 дней", "XP by day over 28 days"))>
                for tick in (0..=max).step_by(step as usize) {
                    <line x1=(left) x2=(width) y1=(format!("{:.1}", y(tick))) y2=(format!("{:.1}", y(tick))) stroke="var(--border)" stroke-width="1"></line>
                    <text x=(left - 8.0) y=(format!("{:.1}", y(tick) + 4.0)) text-anchor="end" font-size="12" fill="var(--muted-foreground)">(tick)</text>
                }
                for (i, (date, day)) in days.iter().enumerate() {
                    let x = left + slot * i as f64 + (slot - bar_w) / 2.0;
                    let mut below = 0;
                    <g>
                        <title>
                            (format!("{}: {} XP", lang.date(*date), day.entry_xp()))
                            if day.minus_total() > 0 {
                                (format!(" ({} −{})", lang.s("в том числе", "including"), day.minus_total()))
                            }
                        </title>
                        // A wider invisible column, so the hover target is bigger than the bar.
                        <rect x=(format!("{:.1}", left + slot * i as f64)) y=(top_pad) width=(format!("{slot:.1}")) height=(plot_h) fill="transparent"></rect>
                        for sphere in Sphere::ALL {
                            let xp = day.sphere_xp()[sphere.index()];
                            if xp > 0 {
                                let (y0, y1) = (y(below), y(below + xp));
                                let _ = { below += xp; };
                                // Two pixels of surface between segments keep them apart without borders.
                                <rect
                                    x=(format!("{x:.1}")) y=(format!("{y1:.1}"))
                                    width=(format!("{bar_w:.1}")) height=(format!("{:.1}", (y0 - y1 - 2.0).max(1.0)))
                                    rx="3" fill=(sphere.css_var())
                                ></rect>
                            }
                        }
                    </g>
                    if date.weekday().num_days_from_monday() == 0 || i == last {
                        <text
                            x=(format!("{:.1}", x + bar_w / 2.0)) y=(height - 6.0) text-anchor="middle" font-size="12"
                            fill=(if i == last { "var(--foreground)" } else { "var(--muted-foreground)" })
                            font-weight=(if i == last { "600" } else { "400" })
                        >
                            (if date.day() <= 7 || i == last { lang.date_short(*date) } else { date.day().to_string() })
                        </text>
                    }
                }
            </svg>
        </div>
    })
}

/// A small pentagon for one week, scaled against the strongest sphere of the weeks shown.
#[component]
async fn week_shape(xp: [i64; 5], top: i64) -> Result<impl View> {
    let (c, r) = (60.0, 44.0);
    let ring = ui::corners(c, c, r, [1.0; 5]);
    Ok(view! {
        <svg viewBox="0 0 120 120" class="mx-auto block w-full max-w-[132px]" aria-hidden="true">
            <polygon points=(ui::pentagon(c, c, r, [1.0; 5])) fill="none" stroke="var(--border)" stroke-width="1.5"></polygon>
            <polygon
                points=(ui::pentagon(c, c, r, xp.map(|v| ui::balance(v, top))))
                fill="color-mix(in oklab, var(--accent) 20%, transparent)" stroke="var(--accent)" stroke-width="2" stroke-linejoin="round"
            ></polygon>
            for sphere in Sphere::ALL {
                let (x, y) = ring[sphere.index()];
                <circle cx=(format!("{x:.1}")) cy=(format!("{y:.1}")) r="3.5" fill=(sphere.css_var())></circle>
            }
        </svg>
    })
}
