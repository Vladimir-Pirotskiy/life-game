//! What the browser tells us about the player: language, theme and time zone, kept in cookies.

use chrono::{DateTime, Datelike, NaiveDate, Timelike, Utc};
use chrono_tz::Tz;
use topcoat::{
    context::Cx,
    cookie::{Cookies, cookies},
    router::request,
};

use crate::core::Sphere;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Lang {
    Ru,
    En,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Theme {
    System,
    Light,
    Dark,
}

impl Theme {
    pub fn code(self) -> &'static str {
        match self {
            Theme::System => "system",
            Theme::Light => "light",
            Theme::Dark => "dark",
        }
    }

    pub fn from_code(code: &str) -> Option<Theme> {
        [Theme::System, Theme::Light, Theme::Dark].into_iter().find(|t| t.code() == code)
    }
}

impl Lang {
    pub fn code(self) -> &'static str {
        match self {
            Lang::Ru => "ru",
            Lang::En => "en",
        }
    }

    pub fn from_code(code: &str) -> Option<Lang> {
        match code {
            "ru" => Some(Lang::Ru),
            "en" => Some(Lang::En),
            _ => None,
        }
    }

    /// Picks the text for this language.
    pub fn s(self, ru: &'static str, en: &'static str) -> &'static str {
        match self {
            Lang::Ru => ru,
            Lang::En => en,
        }
    }

    /// Russian has three plural forms (1 день, 2 дня, 5 дней); English has two.
    pub fn plural(self, n: i64, ru: [&'static str; 3], en: [&'static str; 2]) -> &'static str {
        match self {
            Lang::En => en[usize::from(n != 1)],
            Lang::Ru => {
                let (d, h) = (n.abs() % 10, n.abs() % 100);
                if d == 1 && h != 11 {
                    ru[0]
                } else if (2..=4).contains(&d) && !(12..=14).contains(&h) {
                    ru[1]
                } else {
                    ru[2]
                }
            }
        }
    }

    pub fn sphere(self, sphere: Sphere) -> &'static str {
        match sphere {
            Sphere::Health => self.s("Здоровье", "Health"),
            Sphere::Mind => self.s("Осознанность", "Mindfulness"),
            Sphere::Money => self.s("Деньги", "Money"),
            Sphere::Work => self.s("Эффективность", "Efficiency"),
            Sphere::Growth => self.s("Развитие", "Growth"),
        }
    }

    pub fn action(self, action: &str) -> &'static str {
        match action {
            "rope" => self.s("Скакалка", "Jump rope"),
            "med" => self.s("Медитация", "Meditation"),
            "mood" => self.s("Настроение", "Mood"),
            "save" => self.s("Отложил деньги", "Saved money"),
            "spend" => self.s("Учёт расходов", "Expenses logged"),
            "cv" => self.s("Резюме", "CV"),
            "apply" => self.s("Отклик", "Application"),
            "prep" => self.s("Подготовка к интервью", "Interview prep"),
            "net" => self.s("Нетворкинг", "Networking"),
            "learn" => self.s("Учёба", "Learning"),
            "work" => self.s("Работа", "Work"),
            "sport" => self.s("Тренировка", "Workout"),
            "walk" => self.s("Прогулка", "Walk"),
            "wake" => self.s("Подъём", "Wake-up"),
            "meal" => self.s("Еда", "Meal"),
            "note" => self.s("Заметка", "Note"),
            "minus" => self.s("Минус", "Setback"),
            _ => self.s("Запись", "Entry"),
        }
    }

    /// Short weekday names, Monday first.
    pub fn weekdays(self) -> [&'static str; 7] {
        match self {
            Lang::Ru => ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
            Lang::En => ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        }
    }

    /// "3 декабря" / "December 3".
    pub fn date(self, day: NaiveDate) -> String {
        let m = day.month0() as usize;
        match self {
            Lang::Ru => format!("{} {}", day.day(), ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"][m]),
            Lang::En => format!("{} {}", ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"][m], day.day()),
        }
    }

    /// "3 дек" / "Dec 3".
    pub fn date_short(self, day: NaiveDate) -> String {
        let m = day.month0() as usize;
        match self {
            Lang::Ru => format!("{} {}", day.day(), ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"][m]),
            Lang::En => format!("{} {}", ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m], day.day()),
        }
    }

    /// A week from its Monday: "2–8 ноя" / "Nov 2–8", or "30 ноя – 6 дек" across months.
    pub fn week_range(self, monday: NaiveDate) -> String {
        let sunday = monday + chrono::Days::new(6);
        if monday.month() != sunday.month() {
            return format!("{} – {}", self.date_short(monday), self.date_short(sunday));
        }
        match self {
            Lang::Ru => format!("{}–{}", monday.day(), self.date_short(sunday)),
            Lang::En => format!("{}–{}", self.date_short(monday), sunday.day()),
        }
    }

    /// "Четверг, 3 декабря" / "Thursday, December 3".
    pub fn date_long(self, day: NaiveDate) -> String {
        let w = day.weekday().num_days_from_monday() as usize;
        let name = match self {
            Lang::Ru => ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"][w],
            Lang::En => ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][w],
        };
        format!("{name}, {}", self.date(day))
    }
}

pub struct Prefs {
    pub lang: Lang,
    pub theme: Theme,
    pub tz: Tz,
    pub now: DateTime<Tz>,
}

impl Prefs {
    /// The player's calendar day.
    pub fn today(&self) -> NaiveDate {
        self.now.date_naive()
    }

    pub fn greeting(&self) -> &'static str {
        match self.now.hour() {
            5..=11 => self.lang.s("Доброе утро", "Good morning"),
            12..=17 => self.lang.s("Добрый день", "Good afternoon"),
            18..=22 => self.lang.s("Добрый вечер", "Good evening"),
            _ => self.lang.s("Доброй ночи", "Good night"),
        }
    }

    /// "08:05" in the player's time zone.
    pub fn clock(&self, at: DateTime<Utc>) -> String {
        at.with_timezone(&self.tz).format("%H:%M").to_string()
    }
}

/// Reads the cookies. A missing or broken one falls back: language from `Accept-Language`,
/// theme from the system, time zone UTC.
pub fn prefs(cx: &Cx) -> Prefs {
    let jar = cookies(cx);
    let lang = jar
        .get("lang")
        .and_then(|c| Lang::from_code(c.value()))
        .unwrap_or_else(|| {
            let accepts = request::headers(cx).get("accept-language").and_then(|v| v.to_str().ok()).unwrap_or("");
            if accepts.trim_start().to_lowercase().starts_with("ru") { Lang::Ru } else { Lang::En }
        });
    let theme = jar.get("theme").and_then(|c| Theme::from_code(c.value())).unwrap_or(Theme::System);
    // The browser writes its IANA zone name URL-encoded: `Asia%2FBangkok`.
    let tz = jar
        .get("tz")
        .and_then(|c| c.value().replace("%2F", "/").replace("%2B", "+").parse::<Tz>().ok())
        .unwrap_or(Tz::UTC);
    Prefs { lang, theme, tz, now: Utc::now().with_timezone(&tz) }
}

#[cfg(test)]
mod tests {
    use super::Lang;
    use chrono::NaiveDate;

    #[test]
    fn week_ranges() {
        let monday = NaiveDate::from_ymd_opt(2026, 11, 2).unwrap();
        assert_eq!(Lang::Ru.week_range(monday), "2–8 ноя");
        assert_eq!(Lang::En.week_range(monday), "Nov 2–8");
        let across = NaiveDate::from_ymd_opt(2026, 11, 30).unwrap();
        assert_eq!(Lang::Ru.week_range(across), "30 ноя – 6 дек");
        assert_eq!(Lang::En.week_range(across), "Nov 30 – Dec 6");
    }

    #[test]
    fn russian_plurals() {
        let forms = ["день", "дня", "дней"];
        let en = ["day", "days"];
        for (n, want) in [(1, "день"), (2, "дня"), (5, "дней"), (11, "дней"), (12, "дней"), (21, "день"), (22, "дня"), (0, "дней"), (111, "дней")] {
            assert_eq!(Lang::Ru.plural(n, forms, en), want, "{n}");
        }
        assert_eq!(Lang::En.plural(1, forms, en), "day");
        assert_eq!(Lang::En.plural(0, forms, en), "days");
    }
}
