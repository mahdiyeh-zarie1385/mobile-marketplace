# ADR-0007: Server-Side AI Integration for Marketplace Features

- **Status:** Accepted
- **Date:** 2026-12-11
- **Decision owners:** product owner / AI agent

## Context

The user wants AI-generated product descriptions (Gemini) and a buyer assistant widget. API keys must not be exposed to browsers, and AI endpoints can be abused or incur cost.

## Decision

- Add a backend `ai` module with an `AiTextProvider` port.
- Implement a Gemini adapter using `GEMINI_API_KEY` from the backend environment only.
- Expose `POST /api/v1/ai/description` (seller-owned product title in, description out) and `POST /api/v1/ai/chat` (bounded question, catalog-grounded answer).
- When no key is configured, use a deterministic rule-based fallback and return a clear `ai_mode: "local"` flag; never fail the whole page.
- Rate-limit both endpoints; cap prompt/response lengths; never log raw prompts containing personal data.
- The buyer assistant system instruction must: only recommend real catalog products; state exact prices in Tomans using a configured conversion policy; mention discount percentages when present; and explicitly say when a product is out of stock (`stock_quantity <= 0`). This is a testable requirement in F-029 Phase 3.
- Frontend holds no keys; it calls the backend endpoints with the existing bearer token.

## Alternatives considered

- Calling Gemini directly from Vue: rejected, exposes the key.
- Storing the key in localStorage: rejected.
- No fallback: rejected, makes local development impossible without a key.

## Consequences

- New dependency on Gemini SDK/HTTP client behind one adapter.
- Requires environment documentation and cost monitoring before production.
- AI output must be treated as untrusted text and rendered escaped in Vue.

## References

- F-029 SPEC/PLAN
- ADR-0005 authentication strategy
