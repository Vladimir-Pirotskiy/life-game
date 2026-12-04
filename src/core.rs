//! Game rules. Pure functions: no database, no HTTP, no clock.

pub mod parse;
pub mod stats;

/// One of the five spheres of life. The order is fixed everywhere: colours, charts, the pentagon.
#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub enum Sphere {
    Health,
    Mind,
    Money,
    Work,
    Growth,
}

impl Sphere {
    pub const ALL: [Sphere; 5] = [
        Sphere::Health,
        Sphere::Mind,
        Sphere::Money,
        Sphere::Work,
        Sphere::Growth,
    ];

    /// The one-letter code stored in the database and used in CSS (`--sphere-h`).
    pub fn code(self) -> &'static str {
        match self {
            Sphere::Health => "h",
            Sphere::Mind => "m",
            Sphere::Money => "g",
            Sphere::Work => "e",
            Sphere::Growth => "d",
        }
    }

    pub fn from_code(code: &str) -> Option<Sphere> {
        Sphere::ALL.into_iter().find(|s| s.code() == code)
    }

    pub fn index(self) -> usize {
        self as usize
    }

    pub fn css_var(self) -> &'static str {
        match self {
            Sphere::Health => "var(--sphere-h)",
            Sphere::Mind => "var(--sphere-m)",
            Sphere::Money => "var(--sphere-g)",
            Sphere::Work => "var(--sphere-e)",
            Sphere::Growth => "var(--sphere-d)",
        }
    }
}

/// XP for an entry the game did not recognise, once the player picks its sphere.
pub const XP_MANUAL: i32 = 10;
/// XP for a deed the agent recognised outside the rule list: the same as picking it by hand.
pub const XP_AGENT: i32 = 10;
/// What something that harmed the player costs ("slept little"). Smaller than a gain on purpose:
/// a loss is felt about twice as strongly, and a minus must not make honesty a bad deal.
/// It only eats into the XP of its own day; a day never ends below zero.
pub const XP_MINUS: i32 = 5;
/// Bonus for a day with both steps of the day quest.
pub const XP_DAY_QUEST: i64 = 50;
/// Bonus for a week with all four steps of the job-search quest.
pub const XP_JOB_QUEST: i64 = 200;

/// One deed taken from what the player typed, ready to be saved.
#[derive(Debug)]
pub struct Part {
    /// The player's own words for this deed.
    pub text: String,
    /// The agent's short name for a deed outside the rule list.
    pub label: Option<String>,
    pub parsed: parse::Parsed,
}

impl Part {
    /// Reads every part by the rules alone.
    pub fn by_rules(text: &str) -> Vec<Part> {
        parse::split(text)
            .into_iter()
            .map(|text| Part { parsed: parse::parse(&text), text, label: None })
            .collect()
    }
}
