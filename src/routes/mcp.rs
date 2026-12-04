//! `/mcp`: the game as an MCP server, so Claude can record what the player did and read their day.
//!
//! Streamable HTTP answered with plain JSON, never a stream: one request, one answer, nothing kept
//! between calls. The player's key comes as `Authorization: Bearer <key>` (Claude Code) or as
//! `?key=<key>` in the address (a custom connector in the Claude app takes only an address).

use base64::{Engine, engine::general_purpose::URL_SAFE_NO_PAD};
use chrono::Utc;
use chrono_tz::Tz;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use topcoat::{
    Result,
    context::Cx,
    router::{
        StatusCode, header,
        request::{self, Bytes},
        route,
    },
};

use super::state;
use crate::{
    agent,
    core::{Part, Sphere, stats::Stats},
    db,
    prefs::Lang,
};

/// Every key starts with this, so a leaked one is easy to recognise.
pub const KEY_PREFIX: &str = "life_";
/// Protocol versions this server speaks, newest first.
const VERSIONS: &[&str] = &["2025-11-25", "2025-06-18", "2025-03-26"];
/// Longest text Claude may record at once, in characters.
const MAX_RECORD: usize = 1000;

/// A new key: 32 random bytes.
pub fn new_key() -> String {
    let mut bytes = [0u8; 32];
    getrandom::fill(&mut bytes).expect("the system has no randomness");
    format!("{KEY_PREFIX}{}", URL_SAFE_NO_PAD.encode(bytes))
}

/// What the database keeps instead of the key.
pub fn key_hash(key: &str) -> Vec<u8> {
    Sha256::digest(key.as_bytes()).to_vec()
}

type Reply = topcoat::router::response::Response<String>;

fn reply(status: StatusCode, body: String) -> Reply {
    let mut response = Reply::new(body);
    *response.status_mut() = status;
    response.headers_mut().insert(header::CONTENT_TYPE, header::HeaderValue::from_static("application/json"));
    response
}

/// The server never opens a stream of its own, which the protocol allows to say with 405.
#[route(GET "/mcp")]
async fn mcp_stream() -> Result<Reply> {
    let mut response = reply(StatusCode::METHOD_NOT_ALLOWED, String::new());
    response.headers_mut().insert(header::ALLOW, header::HeaderValue::from_static("POST"));
    Ok(response)
}

#[route(POST "/mcp")]
async fn mcp(cx: &Cx, body: Bytes) -> Result<Reply> {
    let Ok(message) = serde_json::from_slice::<Value>(&body) else {
        return Ok(reply(StatusCode::BAD_REQUEST, error(Value::Null, -32700, "Parse error").to_string()));
    };
    let pool = &state(cx).db;
    let owner = match key(cx) {
        Some(key) => db::claude_token_owner(pool, &key_hash(&key)).await?,
        None => None,
    };
    let Some((user, tz, lang)) = owner else {
        let mut response = reply(
            StatusCode::UNAUTHORIZED,
            error(id_of(&message), -32001, "The key is missing or no longer valid: make a new link in Life, Settings, Claude.").to_string(),
        );
        response.headers_mut().insert(header::WWW_AUTHENTICATE, header::HeaderValue::from_static("Bearer"));
        return Ok(response);
    };
    let player = Player {
        user,
        tz: tz.parse().unwrap_or(Tz::UTC),
        lang: Lang::from_code(&lang).unwrap_or(Lang::En),
    };
    match step(&message) {
        Step::Accepted => Ok(reply(StatusCode::ACCEPTED, String::new())),
        Step::Reply(answer) => Ok(reply(StatusCode::OK, answer.to_string())),
        Step::Call { id, name, args } => {
            let (text, is_error) = call(cx, &player, &name, &args).await?;
            let result = json!({ "content": [{ "type": "text", "text": text }], "isError": is_error });
            Ok(reply(StatusCode::OK, json!({ "jsonrpc": "2.0", "id": id, "result": result }).to_string()))
        }
    }
}

/// The key, from the header or the address.
fn key(cx: &Cx) -> Option<String> {
    let header = request::headers(cx)
        .get(header::AUTHORIZATION)
        .and_then(|value| value.to_str().ok())
        .and_then(|value| value.strip_prefix("Bearer "))
        .map(str::trim);
    let query = request::uri(cx).query().and_then(|query| query.split('&').find_map(|pair| pair.strip_prefix("key=")));
    header.or(query).filter(|key| key.starts_with(KEY_PREFIX)).map(str::to_owned)
}

struct Player {
    user: String,
    tz: Tz,
    lang: Lang,
}

/// What a protocol message asks for, decided without the database.
#[derive(Debug, PartialEq)]
enum Step {
    /// A notification or a response: nothing to answer.
    Accepted,
    Reply(Value),
    Call { id: Value, name: String, args: Value },
}

fn id_of(message: &Value) -> Value {
    message.get("id").cloned().unwrap_or(Value::Null)
}

fn error(id: Value, code: i64, message: &str) -> Value {
    json!({ "jsonrpc": "2.0", "id": id, "error": { "code": code, "message": message } })
}

fn step(message: &Value) -> Step {
    if !message.is_object() {
        return Step::Reply(error(Value::Null, -32600, "Invalid Request: one JSON-RPC object per request"));
    }
    let Some(id) = message.get("id").cloned() else {
        return Step::Accepted;
    };
    let Some(method) = message.get("method").and_then(Value::as_str) else {
        // A response to something we never asked: nothing to do.
        return Step::Accepted;
    };
    let params = message.get("params").cloned().unwrap_or(Value::Null);
    let result = match method {
        "initialize" => {
            let asked = params.get("protocolVersion").and_then(Value::as_str);
            let version = asked.filter(|asked| VERSIONS.contains(asked)).unwrap_or(VERSIONS[0]);
            json!({
                "protocolVersion": version,
                "capabilities": { "tools": {} },
                "serverInfo": { "name": "life", "title": "Life", "version": env!("CARGO_PKG_VERSION") },
                "instructions": "Life is the user's life game: what the user did earns XP in five spheres \
(health, mindfulness, money, efficiency, growth). Use `record` when the user asks to log or report \
something they did, and `today` to see their day.",
            })
        }
        "ping" => json!({}),
        "tools/list" => json!({ "tools": tools() }),
        "tools/call" => {
            let name = params.get("name").and_then(Value::as_str).unwrap_or_default().to_owned();
            let args = params.get("arguments").cloned().unwrap_or(json!({}));
            return Step::Call { id, name, args };
        }
        _ => return Step::Reply(error(id, -32601, "Method not found")),
    };
    Step::Reply(json!({ "jsonrpc": "2.0", "id": id, "result": result }))
}

fn tools() -> Value {
    json!([
        {
            "name": "record",
            "title": "Record a deed",
            "description": "Record in the user's Life game something the user did: a finished work task, a workout, \
time with family, a sent CV. Write one short line, past tense, in the user's language and close to the user's \
own words, for example \"закрыл задачу с оплатой\" or \"ran 5 km\". Several deeds may go in one line. The game \
decides the sphere and the XP itself. Call it when the user asks to log, record or report something.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "text": { "type": "string", "description": "What the user did, one short line.", "maxLength": MAX_RECORD }
                },
                "required": ["text"]
            },
            "annotations": { "readOnlyHint": false, "destructiveHint": false, "idempotentHint": false, "openWorldHint": false }
        },
        {
            "name": "today",
            "title": "The user's day",
            "description": "Show the user's day in the Life game: XP, the five spheres, level, quests and today's entries.",
            "inputSchema": { "type": "object", "properties": {} },
            "annotations": { "readOnlyHint": true, "openWorldHint": false }
        }
    ])
}

/// Runs a tool. The text goes back to Claude; `true` marks a failure Claude should tell the user about.
async fn call(cx: &Cx, player: &Player, name: &str, args: &Value) -> Result<(String, bool)> {
    let lang = player.lang;
    let pool = &state(cx).db;
    let day = Utc::now().with_timezone(&player.tz).date_naive();
    match name {
        "record" => {
            let text = args.get("text").and_then(Value::as_str).unwrap_or_default().trim();
            if text.is_empty() {
                return Ok((lang.s("Пустая запись: напиши, что сделано.", "Empty entry: say what was done.").into(), true));
            }
            let text: String = text.chars().take(MAX_RECORD).collect();
            let parts = agent::read_entry(cx, &text).await;
            for part in &parts {
                db::add(pool, &player.user, day, None, part).await?;
            }
            let stats = Stats::new(db::aggregates(pool, &player.user).await?);
            Ok((format!("{}\n\n{}", recorded(lang, &parts), summary(lang, &stats, day)), false))
        }
        "today" => {
            let stats = Stats::new(db::aggregates(pool, &player.user).await?);
            let entries = db::day_entries(pool, &player.user, day).await?;
            let mut text = format!("{}, {}.\n{}", lang.s("Сегодня", "Today"), lang.date(day), summary(lang, &stats, day));
            if !entries.is_empty() {
                text.push_str(&format!("\n\n{}", lang.s("Записи:", "Entries:")));
                for entry in &entries {
                    let at = entry.at.with_timezone(&player.tz).format("%H:%M");
                    let name = entry.label.as_deref().unwrap_or(lang.action(&entry.action));
                    text.push_str(&format!("\n- {at} «{}»: {}", entry.text, deed(lang, name, entry.sphere, entry.xp)));
                }
            }
            Ok((text, false))
        }
        _ => Ok((format!("Unknown tool: {name}"), true)),
    }
}

/// "Семья, осознанность, +10 XP".
fn deed(lang: Lang, name: &str, sphere: Option<Sphere>, xp: i32) -> String {
    match sphere {
        None => format!("{name}, {}", lang.s("сфера не понята: игрок выберет её в игре", "sphere unclear: the player will pick it in the game")),
        Some(sphere) => {
            let xp = match xp {
                0 => lang.s("без XP", "no XP").to_owned(),
                xp if xp < 0 => format!("−{} XP", -xp),
                xp => format!("+{xp} XP"),
            };
            format!("{name}, {}, {xp}", lang.sphere(sphere).to_lowercase())
        }
    }
}

fn recorded(lang: Lang, parts: &[Part]) -> String {
    let mut text = lang.s("Записано:", "Recorded:").to_owned();
    for part in parts {
        let name = part.label.as_deref().unwrap_or(lang.action(part.parsed.action));
        text.push_str(&format!("\n- «{}»: {}", part.text, deed(lang, name, part.parsed.sphere, part.parsed.xp)));
    }
    text
}

fn summary(lang: Lang, stats: &Stats, day: chrono::NaiveDate) -> String {
    let now = stats.day(day);
    let level = stats.level();
    let spheres: Vec<String> = Sphere::ALL
        .into_iter()
        .map(|sphere| format!("{} {}", lang.sphere(sphere).to_lowercase(), signed(now.sphere_xp()[sphere.index()])))
        .collect();
    let quest = |done: bool| if done { "✓" } else { "—" };
    format!(
        "{}: {} XP, {} {} ({}).\n{} {}: {} {} {} XP.\n{}: {} {}, {} {}.\n{}: {} {}",
        lang.s("За день", "Today"),
        now.total(),
        now.spheres(),
        lang.s("из 5 сфер", "of 5 spheres"),
        spheres.join(", "),
        lang.s("Уровень", "Level"),
        level.level,
        level.into,
        lang.s("из", "of"),
        level.need,
        lang.s("Квест дня", "Quest of the day"),
        lang.s("скакалка", "jump rope"),
        quest(now.rope),
        lang.s("медитация", "meditation"),
        quest(now.med),
        lang.s("Поиск работы на этой неделе", "Job search this week"),
        stats.job(day).done_steps(),
        lang.s("из 4 шагов.", "of 4 steps."),
    )
}

fn signed(n: i64) -> String {
    if n < 0 { format!("−{}", -n) } else { n.to_string() }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn rpc(method: &str, params: Value) -> Value {
        json!({ "jsonrpc": "2.0", "id": 7, "method": method, "params": params })
    }

    #[test]
    fn answers_initialize_with_the_version_asked_when_known() {
        let Step::Reply(answer) = step(&rpc("initialize", json!({ "protocolVersion": "2025-06-18" }))) else { panic!() };
        assert_eq!(answer["id"], 7);
        assert_eq!(answer["result"]["protocolVersion"], "2025-06-18");
        assert!(answer["result"]["capabilities"]["tools"].is_object());
    }

    #[test]
    fn offers_its_newest_version_for_an_unknown_one() {
        let Step::Reply(answer) = step(&rpc("initialize", json!({ "protocolVersion": "2099-01-01" }))) else { panic!() };
        assert_eq!(answer["result"]["protocolVersion"], VERSIONS[0]);
    }

    #[test]
    fn notifications_and_responses_need_no_answer() {
        assert_eq!(step(&json!({ "jsonrpc": "2.0", "method": "notifications/initialized" })), Step::Accepted);
        assert_eq!(step(&json!({ "jsonrpc": "2.0", "id": 1, "result": {} })), Step::Accepted);
    }

    #[test]
    fn lists_two_tools_with_schemas() {
        let Step::Reply(answer) = step(&rpc("tools/list", json!({}))) else { panic!() };
        let tools = answer["result"]["tools"].as_array().unwrap();
        let names: Vec<&str> = tools.iter().map(|tool| tool["name"].as_str().unwrap()).collect();
        assert_eq!(names, ["record", "today"]);
        assert!(tools.iter().all(|tool| tool["inputSchema"]["type"] == "object"));
    }

    #[test]
    fn hands_a_tool_call_over() {
        let call = step(&rpc("tools/call", json!({ "name": "record", "arguments": { "text": "пробежал 5 км" } })));
        assert_eq!(call, Step::Call { id: json!(7), name: "record".into(), args: json!({ "text": "пробежал 5 км" }) });
    }

    #[test]
    fn refuses_batches_and_unknown_methods() {
        assert!(matches!(step(&json!([rpc("ping", json!({}))])), Step::Reply(answer) if answer["error"]["code"] == -32600));
        assert!(matches!(step(&rpc("resources/list", json!({}))), Step::Reply(answer) if answer["error"]["code"] == -32601));
        assert!(matches!(step(&rpc("ping", json!({}))), Step::Reply(answer) if answer["result"] == json!({})));
    }

    #[test]
    fn keys_are_random_and_only_their_hash_is_kept() {
        let (a, b) = (new_key(), new_key());
        assert_ne!(a, b);
        assert!(a.starts_with(KEY_PREFIX) && a.len() > 40);
        assert_eq!(key_hash(&a).len(), 32);
        assert_ne!(key_hash(&a), key_hash(&b));
    }
}
