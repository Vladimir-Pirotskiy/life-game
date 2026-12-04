//! Who is asking. Topcoat has no sign-in of its own and Clerk has no Rust SDK, so the session
//! token is checked here: signature, lifetime, issuer and the origin it was issued for.
//!
//! Layouts do not guard anything. Every page and every POST route calls [`require_user`] itself.

use jsonwebtoken::{Algorithm, Validation, decode};
use serde::Deserialize;
use topcoat::{
    Result,
    context::{Cx, app_context},
    router::{error::see_other, request},
};

use crate::{State, config::Clerk};

pub struct User {
    pub id: String,
}

#[derive(Deserialize)]
struct Claims {
    sub: String,
    azp: Option<String>,
}

/// Checks a Clerk session token and returns the user id.
pub fn verify(token: &str, clerk: &Clerk) -> Option<String> {
    let mut validation = Validation::new(Algorithm::RS256);
    validation.set_issuer(&[clerk.issuer.as_str()]);
    validation.validate_nbf = true;
    // A session token carries no audience; `azp` below plays that role.
    validation.validate_aud = false;
    validation.leeway = 10;
    let claims = clerk.keys.iter().find_map(|key| decode::<Claims>(token, key, &validation).ok())?.claims;
    // Fail closed: a token that does not say which origin it was issued for is not accepted.
    let azp = claims.azp?;
    if !clerk.origins.iter().any(|origin| *origin == azp) {
        return None;
    }
    (!claims.sub.is_empty()).then_some(claims.sub)
}

/// The session token: the `__session` cookie Clerk keeps fresh in the browser.
fn session_token(cx: &Cx) -> Option<&str> {
    let cookie = request::headers(cx).get("cookie")?.to_str().ok()?;
    cookie.split(';').find_map(|pair| pair.trim().strip_prefix("__session="))
}

/// The signed-in user, or a redirect to the page that refreshes the session and comes back.
pub fn require_user(cx: &Cx) -> Result<User> {
    let state = app_context::<State>(cx);
    if let Some(id) = &state.config.dev_user {
        return Ok(User { id: id.clone() });
    }
    let user = state
        .config
        .clerk
        .as_ref()
        .and_then(|clerk| session_token(cx).and_then(|token| verify(token, clerk)));
    match user {
        Some(id) => Ok(User { id }),
        None => {
            // After a POST the browser returns to the page the form was on, not to the action.
            let back = if request::method(cx) == "GET" {
                request::uri(cx).path()
            } else {
                "/app"
            };
            Err(see_other(format!("/auth/refresh?next={back}")).into())
        }
    }
}

#[cfg(test)]
mod tests {
    use std::{
        process::Command,
        sync::OnceLock,
        time::{SystemTime, UNIX_EPOCH},
    };

    use jsonwebtoken::{Algorithm, DecodingKey, EncodingKey, Header, encode};
    use serde::Serialize;

    use super::verify;
    use crate::config::{Clerk, keys_from_jwks};

    const ISSUER: &str = "https://example.clerk.accounts.dev";
    const ORIGIN: &str = "https://life.example";

    /// A throwaway RSA key pair made by `openssl` for this test run: (private, public) PEM.
    /// Nothing secret is kept in the repository.
    fn keys(slot: &'static OnceLock<(String, String)>) -> &'static (String, String) {
        slot.get_or_init(|| {
            let private = Command::new("openssl").args(["genrsa", "2048"]).output().expect("openssl is needed for this test");
            assert!(private.status.success());
            let private = String::from_utf8(private.stdout).unwrap();
            let path = std::env::temp_dir().join(format!("life-test-{}-{:p}.pem", std::process::id(), slot));
            std::fs::write(&path, &private).unwrap();
            let public = Command::new("openssl").args(["rsa", "-pubout", "-in"]).arg(&path).output().unwrap();
            std::fs::remove_file(&path).ok();
            assert!(public.status.success());
            (private, String::from_utf8(public.stdout).unwrap())
        })
    }

    fn ours() -> &'static (String, String) {
        static KEYS: OnceLock<(String, String)> = OnceLock::new();
        keys(&KEYS)
    }

    fn theirs() -> &'static (String, String) {
        static KEYS: OnceLock<(String, String)> = OnceLock::new();
        keys(&KEYS)
    }

    fn clerk() -> Clerk {
        Clerk {
            publishable_key: String::new(),
            frontend_api: "example.clerk.accounts.dev".into(),
            issuer: ISSUER.into(),
            keys: vec![DecodingKey::from_rsa_pem(ours().1.as_bytes()).unwrap()],
            origins: vec![ORIGIN.into()],
        }
    }

    #[derive(Serialize)]
    struct Token<'a> {
        sub: &'a str,
        iss: &'a str,
        #[serde(skip_serializing_if = "Option::is_none")]
        azp: Option<&'a str>,
        exp: u64,
        nbf: u64,
    }

    fn now() -> u64 {
        SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs()
    }

    fn good() -> Token<'static> {
        Token { sub: "user_123", iss: ISSUER, azp: Some(ORIGIN), exp: now() + 60, nbf: now() - 5 }
    }

    fn sign(token: &Token, private_pem: &str) -> String {
        encode(&Header::new(Algorithm::RS256), token, &EncodingKey::from_rsa_pem(private_pem.as_bytes()).unwrap()).unwrap()
    }

    #[test]
    fn accepts_a_fresh_token_for_our_origin() {
        assert_eq!(verify(&sign(&good(), &ours().0), &clerk()).as_deref(), Some("user_123"));
    }

    #[test]
    fn rejects_an_expired_token() {
        let token = Token { exp: now() - 120, ..good() };
        assert_eq!(verify(&sign(&token, &ours().0), &clerk()), None);
    }

    #[test]
    fn rejects_a_token_that_is_not_valid_yet() {
        let token = Token { nbf: now() + 300, ..good() };
        assert_eq!(verify(&sign(&token, &ours().0), &clerk()), None);
    }

    #[test]
    fn rejects_another_issuer() {
        let token = Token { iss: "https://other.clerk.accounts.dev", ..good() };
        assert_eq!(verify(&sign(&token, &ours().0), &clerk()), None);
    }

    #[test]
    fn rejects_a_token_issued_for_another_site() {
        let token = Token { azp: Some("https://evil.example"), ..good() };
        assert_eq!(verify(&sign(&token, &ours().0), &clerk()), None);
    }

    #[test]
    fn rejects_a_token_without_azp() {
        let token = Token { azp: None, ..good() };
        assert_eq!(verify(&sign(&token, &ours().0), &clerk()), None);
    }

    #[test]
    fn rejects_a_token_signed_by_someone_else() {
        assert_eq!(verify(&sign(&good(), &theirs().0), &clerk()), None);
    }

    #[test]
    fn rejects_the_public_key_used_as_a_shared_secret() {
        // The classic algorithm-confusion attack: HS256 with the public key as the secret.
        let forged = encode(&Header::new(Algorithm::HS256), &good(), &EncodingKey::from_secret(ours().1.as_bytes()).unwrap()).unwrap();
        assert_eq!(verify(&forged, &clerk()), None);
    }

    #[test]
    fn rejects_garbage() {
        assert_eq!(verify("", &clerk()), None);
        assert_eq!(verify("a.b.c", &clerk()), None);
    }

    /// The key set Clerk would publish for these public keys.
    fn jwks(public_pems: &[&str]) -> String {
        use base64::Engine;
        let keys: Vec<String> = public_pems
            .iter()
            .enumerate()
            .map(|(i, pem)| {
                let path = std::env::temp_dir().join(format!("life-test-{}-pub-{i}-{:p}.pem", std::process::id(), pem.as_ptr()));
                std::fs::write(&path, pem).unwrap();
                let out = Command::new("openssl").args(["rsa", "-pubin", "-noout", "-modulus", "-in"]).arg(&path).output().unwrap();
                std::fs::remove_file(&path).ok();
                assert!(out.status.success());
                let hex = String::from_utf8(out.stdout).unwrap();
                let hex = hex.trim().strip_prefix("Modulus=").unwrap();
                let bytes: Vec<u8> = (0..hex.len()).step_by(2).map(|at| u8::from_str_radix(&hex[at..at + 2], 16).unwrap()).collect();
                let n = base64::engine::general_purpose::URL_SAFE_NO_PAD.encode(bytes);
                format!(r#"{{"kty":"RSA","use":"sig","alg":"RS256","kid":"key_{i}","n":"{n}","e":"AQAB"}}"#)
            })
            .collect();
        format!(r#"{{"keys":[{}]}}"#, keys.join(","))
    }

    #[test]
    fn accepts_a_token_signed_by_a_published_key() {
        let keys = keys_from_jwks(&jwks(&[&ours().1])).unwrap();
        assert_eq!(verify(&sign(&good(), &ours().0), &Clerk { keys, ..clerk() }).as_deref(), Some("user_123"));
    }

    #[test]
    fn accepts_either_key_while_clerk_rotates() {
        let keys = keys_from_jwks(&jwks(&[&theirs().1, &ours().1])).unwrap();
        assert_eq!(keys.len(), 2);
        assert_eq!(verify(&sign(&good(), &ours().0), &Clerk { keys, ..clerk() }).as_deref(), Some("user_123"));
    }

    #[test]
    fn a_published_key_of_someone_else_does_not_help() {
        let keys = keys_from_jwks(&jwks(&[&theirs().1])).unwrap();
        assert_eq!(verify(&sign(&good(), &ours().0), &Clerk { keys, ..clerk() }), None);
    }

    #[test]
    fn refuses_a_key_set_with_nothing_usable() {
        assert!(keys_from_jwks(r#"{"keys":[]}"#).is_err());
        assert!(keys_from_jwks("<html>not found</html>").is_err());
    }
}
