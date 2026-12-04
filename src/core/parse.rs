//! Turns what the player typed into entries, by plain rules. Works in Russian and English.

use super::Sphere;

/// What one part of an entry turned out to be.
#[derive(Debug, PartialEq, Eq)]
pub struct Parsed {
    /// Stable key of the recognised action, `"other"` when nothing matched.
    pub action: &'static str,
    pub sphere: Option<Sphere>,
    pub xp: i32,
    pub minutes: Option<i32>,
}

struct Rule {
    action: &'static str,
    sphere: Sphere,
    xp: i32,
    /// Whether a number in the text means minutes for this action.
    timed: bool,
    /// Lowercase fragments; any one of them anywhere in the text is a match.
    needles: &'static [&'static str],
    /// Lowercase whole words; needed where a fragment would match too much (`cv`).
    words: &'static [&'static str],
}

/// The first matching rule wins, so the order matters: narrow rules go before broad ones.
const RULES: &[Rule] = &[
    Rule { action: "rope", sphere: Sphere::Health, xp: 30, timed: true, needles: &["скакал", "прыг", "jump", "rope"], words: &[] },
    Rule { action: "med", sphere: Sphere::Mind, xp: 20, timed: true, needles: &["медит", "meditat"], words: &[] },
    Rule { action: "mood", sphere: Sphere::Mind, xp: 5, timed: false, needles: &["настроени", "mood"], words: &[] },
    Rule { action: "save", sphere: Sphere::Money, xp: 20, timed: false, needles: &["отлож", "накоп", "saved", "put aside"], words: &[] },
    Rule { action: "spend", sphere: Sphere::Money, xp: 10, timed: false, needles: &["расход", "потрат", "expens", "spent"], words: &[] },
    Rule { action: "cv", sphere: Sphere::Work, xp: 20, timed: false, needles: &["резюме", "resume"], words: &["cv"] },
    Rule { action: "apply", sphere: Sphere::Work, xp: 10, timed: false, needles: &["отклик", "applied", "application"], words: &[] },
    Rule { action: "prep", sphere: Sphere::Growth, xp: 20, timed: true, needles: &["собес", "интервью", "interview"], words: &[] },
    Rule { action: "net", sphere: Sphere::Work, xp: 10, timed: false, needles: &["знаком", "нетворк", "network", "referral"], words: &[] },
    Rule { action: "learn", sphere: Sphere::Growth, xp: 20, timed: true, needles: &["учил", "читал", "курс", "learn", "stud", "course"], words: &["read"] },
    Rule { action: "work", sphere: Sphere::Work, xp: 20, timed: true, needles: &["работал", "задач", "worked", "focus"], words: &["task", "tasks"] },
    Rule { action: "sport", sphere: Sphere::Health, xp: 30, timed: true, needles: &["трениров", "пробеж", "бегал", "побегал", "спортзал", "workout", "gym"], words: &["ran", "run", "зал"] },
    Rule { action: "walk", sphere: Sphere::Health, xp: 10, timed: true, needles: &["гулял", "прогул", "walk"], words: &[] },
    Rule { action: "wake", sphere: Sphere::Health, xp: 10, timed: false, needles: &["проснул", "woke"], words: &[] },
    Rule { action: "meal", sphere: Sphere::Health, xp: 10, timed: false, needles: &["завтрак", "пообедал", "поужинал", "поел", "breakfast", "lunch", "dinner"], words: &["ate"] },
];

/// Longest entry the game keeps, in characters.
pub const MAX_TEXT: usize = 280;
/// Most actions taken from one submission.
pub const MAX_PARTS: usize = 6;

/// Words that join two actions in one sentence.
const JOINERS: &[&str] = &["и", "and", "потом", "then"];

/// Splits "попрыгал 12 минут и помедитировал 10" into its actions.
pub fn split(text: &str) -> Vec<String> {
    let mut parts = Vec::new();
    for chunk in text.split([',', ';', '\n']) {
        let mut current: Vec<&str> = Vec::new();
        for word in chunk.split_whitespace() {
            if JOINERS.contains(&word.to_lowercase().as_str()) {
                if !current.is_empty() {
                    parts.push(current.join(" "));
                    current.clear();
                }
            } else {
                current.push(word);
            }
        }
        if !current.is_empty() {
            parts.push(current.join(" "));
        }
    }
    parts.truncate(MAX_PARTS);
    for part in &mut parts {
        if part.chars().count() > MAX_TEXT {
            *part = part.chars().take(MAX_TEXT).collect();
        }
    }
    parts
}

/// Recognises one action. Unknown text comes back as `"other"` with no sphere and no XP.
pub fn parse(part: &str) -> Parsed {
    let text = part.to_lowercase();
    let words: Vec<&str> = text
        .split(|c: char| !c.is_alphanumeric())
        .filter(|w| !w.is_empty())
        .collect();
    let rule = RULES.iter().find(|rule| {
        rule.needles.iter().any(|needle| text.contains(needle))
            || rule.words.iter().any(|word| words.contains(word))
    });
    match rule {
        Some(rule) => Parsed {
            action: rule.action,
            sphere: Some(rule.sphere),
            xp: rule.xp,
            minutes: if rule.timed { minutes(&words) } else { None },
        },
        None => Parsed { action: "other", sphere: None, xp: 0, minutes: None },
    }
}

/// What the rules give a known action, looked up by its key. `None` for an unknown key.
pub fn known(action: &str, minutes: Option<i32>) -> Option<Parsed> {
    RULES.iter().find(|rule| rule.action == action).map(|rule| Parsed {
        action: rule.action,
        sphere: Some(rule.sphere),
        xp: rule.xp,
        minutes: if rule.timed { minutes.filter(|n| (1..=24 * 60).contains(n)) } else { None },
    })
}

/// The first whole number in the text, when it is a believable number of minutes.
fn minutes(words: &[&str]) -> Option<i32> {
    words
        .iter()
        .find_map(|word| word.parse::<i32>().ok())
        .filter(|n| (1..=24 * 60).contains(n))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn splits_two_actions_in_russian() {
        assert_eq!(
            split("попрыгал 12 минут и помедитировал 10"),
            ["попрыгал 12 минут", "помедитировал 10"]
        );
    }

    #[test]
    fn splits_on_commas_and_english_joiners() {
        assert_eq!(
            split("Jumped rope 10 min, then meditated And read 20 pages"),
            ["Jumped rope 10 min", "meditated", "read 20 pages"]
        );
    }

    #[test]
    fn joiner_inside_a_word_does_not_split() {
        assert_eq!(split("помедитировал"), ["помедитировал"]);
        assert_eq!(split("sandwich"), ["sandwich"]);
    }

    #[test]
    fn empty_text_gives_nothing() {
        assert!(split("  , и ,").is_empty());
    }

    #[test]
    fn caps_the_number_of_parts_and_their_length() {
        let many = vec!["a"; 20].join(", ");
        assert_eq!(split(&many).len(), MAX_PARTS);
        let long = "я".repeat(MAX_TEXT + 50);
        assert_eq!(split(&long)[0].chars().count(), MAX_TEXT);
    }

    #[test]
    fn rope_with_minutes() {
        let p = parse("Попрыгал 12 минут");
        assert_eq!((p.action, p.sphere, p.xp, p.minutes), ("rope", Some(Sphere::Health), 30, Some(12)));
    }

    #[test]
    fn meditation_in_english() {
        let p = parse("meditated 10 min");
        assert_eq!((p.action, p.sphere, p.minutes), ("med", Some(Sphere::Mind), Some(10)));
    }

    #[test]
    fn job_search_steps() {
        assert_eq!(parse("обновил резюме").action, "cv");
        assert_eq!(parse("updated my CV").action, "cv");
        assert_eq!(parse("откликнулся на вакансию").action, "apply");
        assert_eq!(parse("готовился к интервью 60 минут").action, "prep");
        assert_eq!(parse("написал знакомому").action, "net");
    }

    #[test]
    fn cv_needs_a_whole_word() {
        assert_eq!(parse("bought a cvt gearbox").action, "other");
    }

    #[test]
    fn untimed_action_ignores_numbers() {
        assert_eq!(parse("отложил 5000").minutes, None);
    }

    #[test]
    fn absurd_minutes_are_dropped() {
        assert_eq!(parse("читал 99999").minutes, None);
    }

    #[test]
    fn unknown_text_is_other() {
        let p = parse("починил кран");
        assert_eq!((p.action, p.sphere, p.xp), ("other", None, 0));
    }
}
