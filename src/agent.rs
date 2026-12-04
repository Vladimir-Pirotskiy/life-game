//! The agent: a language model that reads what the rules did not understand. It splits the
//! entry into deeds, says which sphere each belongs to and names it in a word or two.
//!
//! It is reached through Vercel AI Gateway. On Vercel the platform hands every request a
//! short-lived token for it, so nothing secret is stored; elsewhere `AI_GATEWAY_API_KEY` is used.
//! Without either, or when the call fails, the game keeps the rules' reading.

use std::time::Duration;

use serde::Deserialize;
use serde_json::json;
use topcoat::{context::Cx, router::request};

use crate::{
    State,
    core::{
        Part, Sphere, XP_AGENT, XP_MINUS,
        parse::{MAX_PARTS, MAX_TEXT, Parsed, known},
    },
};

const URL: &str = "https://ai-gateway.vercel.sh/v1/chat/completions";
/// Debug builds only: another address with the same API, such as a stand-in for tests.
const URL_ENV: &str = "LIFE_AGENT_URL";
/// Fast, cheap, good with Russian, and covered by AI Gateway's free monthly credit (Claude models
/// are not, as of 2026-12-04: they answer 403 until paid credit is bought).
pub const DEFAULT_MODEL: &str = "google/gemini-2.5-flash";
/// Longest entry sent to the model, in characters.
const MAX_INPUT: usize = 1000;
/// Longest name the agent may give a deed, in characters (the database allows 40).
const MAX_LABEL: usize = 40;

/// The actions the rules know, as the model is told about them. The keys must exist in the rules.
const ACTIONS: &[(&str, &str)] = &[
    ("rope", "jumped rope"),
    ("med", "meditated"),
    ("mood", "noted their mood"),
    ("save", "put money aside, saved"),
    ("spend", "logged or reviewed expenses"),
    ("cv", "worked on their CV or résumé"),
    ("apply", "applied for a job"),
    ("prep", "prepared for a job interview"),
    ("net", "networking: wrote to or met a professional contact"),
    ("learn", "studied, read, took a course"),
    ("work", "focused work on tasks"),
    ("sport", "workout, run, gym"),
    ("walk", "went for a walk"),
    ("wake", "got up on time or early"),
    ("meal", "had a proper meal"),
];

/// The credential for AI Gateway, when there is one.
pub fn credential(cx: &Cx) -> Option<String> {
    let header = request::headers(cx)
        .get("x-vercel-oidc-token")
        .and_then(|value| value.to_str().ok())
        .filter(|token| !token.is_empty())
        .map(str::to_owned);
    header.or_else(|| topcoat::context::app_context::<State>(cx).config.ai_key.clone())
}

/// What the player typed, read into deeds: by the rules when they understand all of it,
/// otherwise by the agent.
pub async fn read_entry(cx: &Cx, text: &str) -> Vec<Part> {
    let by_rules = Part::by_rules(text);
    if by_rules.iter().all(|part| part.parsed.sphere.is_some()) {
        return by_rules;
    }
    let Some(credential) = credential(cx) else {
        return by_rules;
    };
    let model = topcoat::context::app_context::<State>(cx).config.agent_model.clone();
    match read(text, &model, credential).await {
        Ok(parts) => parts,
        Err(problem) => {
            eprintln!("life: {problem}");
            by_rules
        }
    }
}

/// Asks the model. The error is a sentence for the log.
pub async fn read(text: &str, model: &str, credential: String) -> Result<Vec<Part>, String> {
    let text: String = text.chars().take(MAX_INPUT).collect();
    let body = request_body(&text, model).to_string();
    let url = std::env::var(URL_ENV).ok().filter(|_| cfg!(debug_assertions)).unwrap_or_else(|| URL.into());
    let call = move || -> Result<(u16, String), ureq::Error> {
        let mut response = ureq::post(url)
            .config()
            .http_status_as_error(false)
            .timeout_connect(Some(Duration::from_secs(4)))
            .timeout_global(Some(Duration::from_secs(20)))
            .build()
            .header("authorization", format!("Bearer {credential}"))
            .header("content-type", "application/json")
            .send(body)?;
        let status = response.status().as_u16();
        Ok((status, response.body_mut().read_to_string()?))
    };
    let (status, reply) = tokio::task::spawn_blocking(call)
        .await
        .map_err(|e| format!("agent: {e}"))?
        .map_err(|e| format!("agent: {e}"))?;
    if status != 200 {
        let start: String = reply.chars().take(300).collect();
        return Err(format!("agent: AI Gateway answered {status}: {start}"));
    }
    parts_from_reply(&reply).map_err(|problem| format!("agent: {problem}"))
}

fn request_body(text: &str, model: &str) -> serde_json::Value {
    let actions = ACTIONS
        .iter()
        .map(|(key, meaning)| format!("- {key}: {meaning}"))
        .collect::<Vec<_>>()
        .join("\n");
    let system = format!(
        "You read entries in a life game. The player writes, in Russian or English, what they did today, \
often in one run-on sentence without punctuation. Split the entry into separate deeds and sort each one.

Spheres:
- h, health: the body. Sleep, sport, walks, food, doctors.
- m, mindfulness: the mind and the heart. Meditation, mood, rest, time with family and friends, \
making someone happy, gifts, playing with the kids.
- g, money: earning, saving, spending, budgeting.
- e, efficiency: work, job search, chores, errands, duties such as taking the kids to school, being on time.
- d, growth: learning, reading, courses, practising a skill, interview preparation.

Known actions:
{actions}

For every deed give:
- text: the player's own words for this deed, copied from the entry, not rewritten.
- label: a name of one to three words in the language of the entry, such as \"Семья\" or \"Сон\".
- action: the key of a known action when the deed clearly is that action, otherwise \"other\".
- sphere: h, m, g, e or d.
- minutes: how long it took in minutes when the entry says so, otherwise 0.
- effect: \"good\" when the player did something good for themselves or others, however small. \
\"bad\" when it harmed the player: slept little, skipped meals, overate junk food, smoked, drank, \
overspent, doomscrolled for hours, quarrelled. \"neutral\" for a plain fact or for something \
not done (\"did not meditate\" is neutral, not bad: the game never punishes for what was skipped). A bad deed costs a little XP of that day only.

Fragments about one deed belong together: \"took the kids to school, was not late\" is one deed, \
and so is \"went to bed at 3, slept four hours\": one event told from two sides is one deed. \
At most {MAX_PARTS} deeds."
    );
    let part = json!({
        "type": "object",
        "properties": {
            "text": { "type": "string" },
            "label": { "type": "string" },
            "action": { "type": "string" },
            "sphere": { "type": "string", "enum": ["h", "m", "g", "e", "d"] },
            "minutes": { "type": "integer" },
            "effect": { "type": "string", "enum": ["good", "neutral", "bad"] }
        },
        "required": ["text", "label", "action", "sphere", "minutes", "effect"],
        "additionalProperties": false
    });
    json!({
        "model": model,
        // No `temperature`: some models (Claude Haiku 5.5) refuse it.
        "max_tokens": 1000,
        "messages": [
            { "role": "system", "content": system },
            { "role": "user", "content": text }
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "entry",
                "strict": true,
                "schema": {
                    "type": "object",
                    "properties": { "parts": { "type": "array", "items": part } },
                    "required": ["parts"],
                    "additionalProperties": false
                }
            }
        }
    })
}

#[derive(Deserialize)]
struct Completion {
    choices: Vec<Choice>,
}

#[derive(Deserialize)]
struct Choice {
    message: Message,
}

#[derive(Deserialize)]
struct Message {
    content: Option<String>,
}

#[derive(Deserialize)]
struct Reading {
    parts: Vec<RawPart>,
}

#[derive(Deserialize)]
struct RawPart {
    text: String,
    label: Option<String>,
    action: Option<String>,
    sphere: Option<String>,
    minutes: Option<i64>,
    effect: Option<String>,
}

/// The deeds in a chat-completion reply. Everything the model says is checked, never trusted.
fn parts_from_reply(reply: &str) -> Result<Vec<Part>, String> {
    let completion: Completion = serde_json::from_str(reply).map_err(|e| format!("not a chat completion: {e}"))?;
    let content = completion
        .choices
        .into_iter()
        .next()
        .and_then(|choice| choice.message.content)
        .ok_or("the reply has no text")?;
    // A model may still wrap the object in prose or a code fence.
    let json = match (content.find('{'), content.rfind('}')) {
        (Some(start), Some(end)) if start < end => &content[start..=end],
        _ => return Err(format!("no JSON object in: {}", content.chars().take(200).collect::<String>())),
    };
    let reading: Reading = serde_json::from_str(json).map_err(|e| format!("unexpected answer: {e}"))?;
    let parts = one_minus_per_sphere(reading.parts.into_iter().filter_map(part).collect());
    let parts: Vec<Part> = parts.into_iter().take(MAX_PARTS).collect();
    if parts.is_empty() {
        return Err("the answer has no deeds".into());
    }
    Ok(parts)
}

/// One entry costs at most one minus per sphere: \"went to bed at 3, slept four hours\" is one bad
/// night even when the model splits it. Later bad deeds of the same sphere join the first one.
fn one_minus_per_sphere(parts: Vec<Part>) -> Vec<Part> {
    let mut kept: Vec<Part> = Vec::with_capacity(parts.len());
    for part in parts {
        let same = kept.iter_mut().find(|k| k.parsed.xp < 0 && part.parsed.xp < 0 && k.parsed.sphere == part.parsed.sphere);
        match same {
            Some(first) => {
                let joined = format!("{}, {}", first.text, part.text);
                first.text = joined.chars().take(MAX_TEXT).collect();
            }
            None => kept.push(part),
        }
    }
    kept
}

fn part(raw: RawPart) -> Option<Part> {
    let text: String = raw.text.trim().chars().take(MAX_TEXT).collect();
    if text.is_empty() {
        return None;
    }
    let minutes = raw.minutes.and_then(|n| i32::try_from(n).ok());
    let effect = raw.effect.as_deref().unwrap_or("good");
    let counts = effect == "good";
    let sphere = raw.sphere.as_deref().and_then(Sphere::from_code);
    let label = raw
        .label
        .map(|label| label.trim().chars().take(MAX_LABEL).collect::<String>())
        .filter(|label| !label.is_empty());
    if counts && let Some(parsed) = raw.action.as_deref().and_then(|action| known(action, minutes)) {
        // A known action gets exactly what the rules give it, so quests count it the same way.
        return Some(Part { text, label: None, parsed });
    }
    let parsed = match (sphere, counts) {
        (Some(_), true) => Parsed { action: "other", sphere, xp: XP_AGENT, minutes: minutes.filter(|n| (1..=24 * 60).contains(n)) },
        (Some(_), false) if effect == "bad" => Parsed { action: "minus", sphere, xp: -XP_MINUS, minutes: None },
        (Some(_), false) => Parsed { action: "note", sphere, xp: 0, minutes: None },
        // No sphere: the player is asked, as with an entry the rules did not understand.
        (None, _) => Parsed { action: "other", sphere: None, xp: 0, minutes: None },
    };
    Some(Part { text, label, parsed })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn reply(content: &str) -> String {
        json!({ "choices": [{ "message": { "role": "assistant", "content": content } }] }).to_string()
    }

    #[test]
    fn every_action_the_model_hears_about_is_known() {
        for (key, _) in ACTIONS {
            assert!(known(key, None).is_some(), "{key} is not in the rules");
        }
    }

    #[test]
    fn reads_a_run_on_sentence() {
        let content = r#"{"parts":[
            {"text":"я мало спал","label":"Сон","action":"other","sphere":"h","minutes":null,"effect":"bad"},
            {"text":"отвез детей в школу не опоздал","label":"Дела","action":"other","sphere":"e","minutes":null,"effect":"good"},
            {"text":"обрадовал эмму подарил ей сквиши","label":"Семья","action":"other","sphere":"m","minutes":null,"effect":"good"}
        ]}"#;
        let parts = parts_from_reply(&reply(content)).unwrap();
        assert_eq!(parts.len(), 3);
        assert_eq!((parts[0].parsed.action, parts[0].parsed.sphere, parts[0].parsed.xp), ("minus", Some(Sphere::Health), -XP_MINUS));
        assert_eq!(parts[1].parsed.sphere, Some(Sphere::Work));
        assert_eq!(parts[1].parsed.xp, XP_AGENT);
        assert_eq!(parts[2].label.as_deref(), Some("Семья"));
        assert_eq!(parts[2].parsed.sphere, Some(Sphere::Mind));
    }

    #[test]
    fn a_known_action_gets_the_rules_xp_and_sphere() {
        let content = r#"{"parts":[{"text":"помедитировал минут 10","label":"Медитация","action":"med","sphere":"h","minutes":10,"effect":"good"}]}"#;
        let parts = parts_from_reply(&reply(content)).unwrap();
        assert_eq!(parts[0].parsed, known("med", Some(10)).unwrap());
        assert_eq!(parts[0].parsed.sphere, Some(Sphere::Mind));
        assert_eq!(parts[0].label, None);
    }

    #[test]
    fn a_missed_known_action_is_only_a_note_not_a_minus() {
        let content = r#"{"parts":[{"text":"не помедитировал","label":"Медитация","action":"med","sphere":"m","minutes":null,"effect":"neutral"}]}"#;
        let parts = parts_from_reply(&reply(content)).unwrap();
        assert_eq!((parts[0].parsed.action, parts[0].parsed.xp), ("note", 0));
    }

    #[test]
    fn a_bad_known_action_is_a_minus_not_a_gain() {
        let content = r#"{"parts":[{"text":"съел три бургера на ужин","label":"Переел","action":"meal","sphere":"h","minutes":0,"effect":"bad"}]}"#;
        let parts = parts_from_reply(&reply(content)).unwrap();
        assert_eq!((parts[0].parsed.action, parts[0].parsed.xp), ("minus", -XP_MINUS));
        assert_eq!(parts[0].label.as_deref(), Some("Переел"));
    }

    #[test]
    fn one_bad_night_told_twice_costs_one_minus() {
        let content = r#"{"parts":[
            {"text":"лег в 3 ночи","label":"Поздний отход ко сну","action":"other","sphere":"h","minutes":0,"effect":"bad"},
            {"text":"сходил в зал","label":"Зал","action":"sport","sphere":"h","minutes":0,"effect":"good"},
            {"text":"спал часа четыре","label":"Сон","action":"other","sphere":"h","minutes":0,"effect":"bad"},
            {"text":"потратил всё на ерунду","label":"Траты","action":"other","sphere":"g","minutes":0,"effect":"bad"}
        ]}"#;
        let parts = parts_from_reply(&reply(content)).unwrap();
        let minuses: Vec<(&str, Option<Sphere>)> = parts.iter().filter(|p| p.parsed.xp < 0).map(|p| (p.text.as_str(), p.parsed.sphere)).collect();
        assert_eq!(minuses, [("лег в 3 ночи, спал часа четыре", Some(Sphere::Health)), ("потратил всё на ерунду", Some(Sphere::Money))]);
        assert_eq!(parts.len(), 3, "the good deed in the same sphere stays as it is");
    }

    #[test]
    fn checks_what_the_model_says() {
        let long = "x".repeat(400);
        let content = format!(
            r#"Here you go: ```json
            {{"parts":[
                {{"text":"  ","label":"","action":"other","sphere":"h","minutes":null,"effect":"good"}},
                {{"text":"{long}","label":"{long}","action":"rope","sphere":"zz","minutes":99999,"effect":"good"}},
                {{"text":"что-то","label":"Что-то","action":"other","sphere":"zz","minutes":null,"effect":"good"}}
            ]}}```"#
        );
        let parts = parts_from_reply(&reply(&content)).unwrap();
        assert_eq!(parts.len(), 2, "the empty part is dropped");
        assert_eq!(parts[0].text.chars().count(), MAX_TEXT);
        assert_eq!(parts[0].parsed.minutes, None, "99999 minutes is not believable");
        assert_eq!(parts[0].parsed.action, "rope");
        assert_eq!(parts[1].parsed.sphere, None, "an unknown sphere leaves the choice to the player");
        assert_eq!(parts[1].parsed.xp, 0);
    }

    #[test]
    fn keeps_at_most_six_deeds() {
        let one = r#"{"text":"гулял","label":"Прогулка","action":"walk","sphere":"h","minutes":null,"effect":"good"}"#;
        let content = format!(r#"{{"parts":[{}]}}"#, vec![one; 9].join(","));
        assert_eq!(parts_from_reply(&reply(&content)).unwrap().len(), MAX_PARTS);
    }

    #[test]
    fn refuses_answers_without_deeds() {
        assert!(parts_from_reply(&reply(r#"{"parts":[]}"#)).is_err());
        assert!(parts_from_reply(&reply("sorry, I can't")).is_err());
        assert!(parts_from_reply("<html>").is_err());
    }
}
