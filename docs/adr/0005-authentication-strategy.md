# ADR-0005: Short-Lived JWT Access Tokens with In-Memory Storage

- **Status:** Accepted
- **Date:** 2026-11-26
- **Decision owners:** product owner / AI agent

## Context

The Vue 3 frontend is browser-first and the FastAPI backend must enforce authorization server-side. We need a token strategy that supports short-lived credentials, avoids long-lived credentials in browser storage, and defines refresh, revocation, storage, and CSRF/XSS mitigations before bearer tokens are used.

## Decision

Issue a short-lived JWT access token (HS256, 15 minutes) on successful login. Claims: `sub` (user id), `roles`, `email_verified`, `iat`, `exp`, `jti`, `iss`, `aud`. The token is returned in the login JSON response and held only in frontend memory; the client sends it as `Authorization: Bearer <token>`. The backend validates signature, expiry, issuer, and audience on every protected request and derives identity/roles only from the token and persisted user state.

Refresh and revocation strategy (defined now, implemented as follow-up identity work):
- A long-lived refresh token will be stored in a `Secure`, `HttpOnly`, `SameSite=Lax` cookie with an explicit path, never in localStorage.
- Refresh tokens will rotate on use; each token has a stored `jti` so replay can be detected and the token family revoked.
- Revocation of access tokens will use a short deny-list keyed by `jti` until natural expiry; this requires a shared store before horizontal scaling.
- Cookie-authenticated state-changing endpoints (the refresh endpoint) require CSRF protection; the access-token bearer endpoints do not rely on cookies and are not CSRF-exposed.
- XSS mitigation: no tokens in localStorage, strict output encoding in Vue templates, CSP planned in production hardening.

For F-002 specifically, only access tokens are implemented. Refresh, rotation, and revocation are deferred but the schema and claim model (`jti`) leave room for them.

## Alternatives considered

- **Session cookie only:** simpler CSRF story but requires server-side session state and complicates horizontal scaling; rejected for the initial bearer-token approach, though cookies are retained for future refresh.
- **Long-lived JWT in localStorage:** rejected because XSS can exfiltrate it and there is no clean revocation path.
- **Opaque tokens only:** requires a token lookup store on every request; rejected for the first increment to avoid extra infrastructure.

## Consequences

- Access tokens expire quickly; users re-authenticate or use the future refresh flow.
- A stolen access token is useful for at most 15 minutes.
- Token payloads are readable; only non-sensitive claims are included.
- Signing secret rotation invalidates all tokens; a documented rotation procedure is required before production.
- A shared rate-limit/revocation store is required before horizontal scaling; tracked in production hardening.
