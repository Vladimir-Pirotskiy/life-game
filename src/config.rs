//! Settings read from the environment once, at start.

use std::env;

use base64::Engine;
use jsonwebtoken::DecodingKey;

/// The Clerk application this server trusts.
pub struct Clerk {
    pub publishable_key: String,
    /// Host of the Clerk Frontend API, such as `example.clerk.accounts.dev`.
    pub frontend_api: String,
    /// The `iss` claim of every session token.
    pub issuer: String,
    /// Public key that session tokens are signed with.
    pub key: DecodingKey,
    /// Origins the game is served from; the token's `azp` claim must be one of them.
    pub origins: Vec<String>,
}

impl Clerk {
    pub fn script_src(&self, package: &str) -> String {
        format!("https://{}/npm/{package}", self.frontend_api)
    }
}

pub struct Config {
    pub database_url: String,
    pub clerk: Option<Clerk>,
    /// Debug builds only: act as this user without signing in. Lets a contributor run the game
    /// with no Clerk application. Release builds never read it.
    pub dev_user: Option<String>,
}

impl Config {
    pub fn from_env() -> Result<Config, String> {
        let database_url = var("DATABASE_URL").ok_or("DATABASE_URL is not set")?;
        let clerk = match var("CLERK_PUBLISHABLE_KEY") {
            Some(key) => Some(clerk(key)?),
            None => None,
        };
        let dev_user = if cfg!(debug_assertions) { var("LIFE_DEV_USER") } else { None };
        if clerk.is_none() && dev_user.is_none() {
            return Err("CLERK_PUBLISHABLE_KEY is not set (a debug build can use LIFE_DEV_USER instead)".into());
        }
        Ok(Config { database_url, clerk, dev_user })
    }
}

fn var(name: &str) -> Option<String> {
    env::var(name).ok().map(|v| v.trim().to_owned()).filter(|v| !v.is_empty())
}

fn clerk(publishable_key: String) -> Result<Clerk, String> {
    let frontend_api = frontend_api(&publishable_key)
        .ok_or("CLERK_PUBLISHABLE_KEY is not a Clerk publishable key")?;
    let pem = var("CLERK_JWT_KEY")
        .ok_or("CLERK_JWT_KEY is not set: copy the JWKS public key (PEM) from the Clerk dashboard")?
        // Secret stores often keep a PEM on one line with literal `\n`.
        .replace("\\n", "\n");
    let key = DecodingKey::from_rsa_pem(pem.as_bytes())
        .map_err(|e| format!("CLERK_JWT_KEY is not an RSA public key in PEM: {e}"))?;
    let mut origins: Vec<String> = var("APP_ORIGINS")
        .map(|list| list.split(',').map(|o| o.trim().trim_end_matches('/').to_owned()).filter(|o| !o.is_empty()).collect())
        .unwrap_or_default();
    // On Vercel every deployment is told its own addresses, so they need no listing by hand.
    for name in ["VERCEL_URL", "VERCEL_BRANCH_URL", "VERCEL_PROJECT_PRODUCTION_URL"] {
        if let Some(host) = var(name) {
            origins.push(format!("https://{host}"));
        }
    }
    if origins.is_empty() {
        if !cfg!(debug_assertions) {
            return Err("APP_ORIGINS is not set: list the origins the game is served from, comma-separated".into());
        }
        origins = vec!["http://localhost:3000".into(), "http://127.0.0.1:3000".into()];
    }
    Ok(Clerk { issuer: format!("https://{frontend_api}"), publishable_key, frontend_api, key, origins })
}

/// A publishable key is `pk_test_` or `pk_live_` followed by base64 of the Frontend API host and `$`.
pub fn frontend_api(publishable_key: &str) -> Option<String> {
    let encoded = publishable_key
        .strip_prefix("pk_test_")
        .or_else(|| publishable_key.strip_prefix("pk_live_"))?;
    let bytes = base64::engine::general_purpose::STANDARD_NO_PAD
        .decode(encoded.trim_end_matches('='))
        .ok()?;
    let host = String::from_utf8(bytes).ok()?;
    let host = host.strip_suffix('$')?;
    let valid = !host.is_empty()
        && host.contains('.')
        && host.chars().all(|c| c.is_ascii_alphanumeric() || c == '.' || c == '-');
    valid.then(|| host.to_owned())
}

#[cfg(test)]
mod tests {
    use super::frontend_api;

    #[test]
    fn decodes_the_frontend_api_host() {
        // base64("example.clerk.accounts.dev$")
        assert_eq!(
            frontend_api("pk_test_ZXhhbXBsZS5jbGVyay5hY2NvdW50cy5kZXYk").as_deref(),
            Some("example.clerk.accounts.dev")
        );
    }

    #[test]
    fn rejects_other_strings() {
        assert_eq!(frontend_api("sk_test_ZXhhbXBsZS5jbGVyay5hY2NvdW50cy5kZXYk"), None);
        assert_eq!(frontend_api("pk_test_!!!"), None);
        // base64("evil.example/path$"): a host cannot hold a slash.
        assert_eq!(frontend_api("pk_test_ZXZpbC5leGFtcGxlL3BhdGgk"), None);
    }
}
