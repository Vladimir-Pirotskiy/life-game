// The whole browser side of the game. Pages are rendered on the server and work as plain
// documents and forms; this file adds what a document cannot do by itself.
import "@ui-sdk/web/segmented-control"

declare global {
  interface Window {
    Clerk?: any
    __internal_ClerkUICtor?: unknown
  }
}

// The server needs the player's time zone to know which day it is for them.
const zone = Intl.DateTimeFormat().resolvedOptions().timeZone
if (zone) {
  document.cookie = `tz=${encodeURIComponent(zone)}; Path=/; Max-Age=31536000; SameSite=Lax`
}

// A setting applies as soon as it is picked: no Save button.
for (const form of document.querySelectorAll<HTMLFormElement>("form[data-autosubmit]")) {
  form.addEventListener("valuechange", () => setTimeout(() => form.requestSubmit(), 0))
  for (const control of form.querySelectorAll("ui-segmented-control")) {
    control.addEventListener("valuechange", () => setTimeout(() => form.requestSubmit(), 0))
  }
}

// Only paths of this site, so a crafted link cannot send the player elsewhere after sign-in.
function safeNext(next: string | null): string {
  return next && /^\/[A-Za-z0-9/_-]*$/.test(next) && !next.startsWith("//") ? next : "/app"
}

const BOUNCES = "life-auth-bounces"

async function startClerk() {
  const Clerk = window.Clerk
  if (!Clerk) return
  await Clerk.load({ ui: { ClerkUI: window.__internal_ClerkUICtor } })

  const signIn = document.querySelector<HTMLDivElement>("[data-clerk='sign-in']")
  if (signIn) {
    if (Clerk.isSignedIn) return location.replace("/app")
    Clerk.mountSignIn(signIn, {
      withSignUp: true,
      fallbackRedirectUrl: "/app",
      signUpFallbackRedirectUrl: "/app",
    })
    return
  }

  // The session cookie lives for a minute. This page is where the server sends a request whose
  // cookie has run out: get a fresh one and go back.
  const refresh = document.querySelector<HTMLElement>("[data-clerk='refresh']")
  if (refresh) {
    if (!Clerk.isSignedIn) return location.replace("/sign-in")
    const bounces = Number(sessionStorage.getItem(BOUNCES) ?? 0)
    if (bounces >= 3) {
      // The server keeps refusing a session Clerk calls valid: stop instead of looping.
      sessionStorage.removeItem(BOUNCES)
      refresh.querySelector("[data-wait]")?.setAttribute("hidden", "")
      refresh.querySelector("[data-failed]")?.removeAttribute("hidden")
      return
    }
    sessionStorage.setItem(BOUNCES, String(bounces + 1))
    await Clerk.session?.getToken({ skipCache: true })
    return location.replace(safeNext(new URLSearchParams(location.search).get("next")))
  }

  sessionStorage.removeItem(BOUNCES)

  const account = document.querySelector<HTMLDivElement>("[data-clerk='user-button']")
  if (account) Clerk.mountUserButton(account)

  for (const button of document.querySelectorAll<HTMLElement>("[data-sign-out]")) {
    button.addEventListener("click", () => Clerk.signOut({ redirectUrl: "/sign-in" }))
  }

  // A tab left in the background may hold a stale cookie. Refresh it before a form goes out,
  // so what the player typed is not lost to a sign-in round trip.
  document.addEventListener("submit", async (event) => {
    const form = event.target as HTMLFormElement
    if (form.dataset.fresh) return
    event.preventDefault()
    try {
      await Clerk.session?.getToken()
    } catch {
      // Offline or signed out: let the server answer.
    }
    form.dataset.fresh = "1"
    form.requestSubmit(event.submitter)
  })
}

window.addEventListener("load", startClerk)

export {}
