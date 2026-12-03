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
/// Bonus for a day with both steps of the day quest.
pub const XP_DAY_QUEST: i64 = 50;
/// Bonus for a week with all four steps of the job-search quest.
pub const XP_JOB_QUEST: i64 = 200;
