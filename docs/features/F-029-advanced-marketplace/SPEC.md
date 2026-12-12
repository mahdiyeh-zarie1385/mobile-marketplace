# Feature Specification — F-029 Advanced Marketplace Upgrade

- Status: Done (all four phases delivered)
- Owner: AI agent / product owner
- Related backlog item: `F-029`
- Related ADRs: `docs/adr/0007-ai-integrations.md` (draft)
- Source request: user (Persian, 2026-12-11), adapted from Next.js/Supabase wording to the actual Vue 3 + FastAPI stack

## 1. Problem and objective

Elevate the existing marketplace to a professional, portfolio-grade level: modern responsive UI, skeleton loading, dark mode, smooth animations, advanced catalog interactions, toast feedback, AI-assisted seller descriptions and buyer assistant, plus security/SEO hardening.

## 2. Scope (phases)

### Phase 1 — UI/UX
- Responsive layouts down to 360px, mobile navigation.
- Skeleton loading components replacing plain "Loading…" text.
- Smooth hover/focus transitions on cards, buttons, inputs.
- Dark mode with persisted preference and `prefers-color-scheme` fallback.
- Respect `prefers-reduced-motion`.

### Phase 2 — Marketplace capabilities
- Catalog: professional pagination plus "load more"/infinite scroll using existing `/api/v1/catalog/products` pagination.
- Live search with debounce; advanced filters for category, price range, and real discount percentage (discount fields added in Phase 2).
- Toast notification system for success/error feedback on product, seller, and admin actions.

### Phase 3 — AI (requires ADR-0007 approval)
- Seller "تولید هوشمند توضیحات" button: backend calls Gemini through a server-side adapter using `GEMINI_API_KEY`; frontend never receives the key.
- Buyer AI assistant widget: answers product questions using catalog data and an adapter; falls back to a rule-based responder when no key is configured.
- Both endpoints rate-limited and input-validated.

### Phase 3 — Buyer assistant system instruction (required exact logic)

The system prompt sent to the model MUST enforce all of the following:

1. **Only suggest products that exist in the real catalog.** Never invent a product, title, price, or seller. Every recommendation must come from the catalog records provided in the request context.
2. **State exact prices in Tomans.** Use the configured Toman conversion policy/rate; do not guess or omit the price. If no rate is configured, say prices are unavailable in Tomans rather than fabricating a figure (open decision D-4).
3. **Mention discount percentages explicitly** when a product has a discount, using the stored `discount_percent` value.
4. **Be honest about availability.** If `stock_quantity <= 0`, explicitly say the product is out of stock and do not recommend buying it. If stock is low but positive, say stock is limited.
5. Answer in Persian (Farsi), concisely, with no invented specifications beyond the catalog data.

This instruction must be covered by backend tests (prompt-content test) and by a local-fallback test that obeys the same rules.

### Phase 4 — Technical hardening
- Security review: ownership checks, rate limits, secret handling, dependency posture.
- SEO: router-driven document title/meta tags and JSON-LD for product detail (Vue equivalent of Next.js Metadata).

## 2.1 Approved decisions
- **D-1:** Deliver phase-by-phase with test/build checkpoints after each phase.
- **D-2:** ADR-0007 approved: server-side Gemini adapter, `GEMINI_API_KEY` never in frontend, local fallback, rate limits.
- **D-3:** Add real `discount_price` + `discount_currency` fields to products via Alembic in Phase 2 and implement a genuine discount filter.
- **D-4:** Toman prices are derived deterministically from configured backend rates `TOMAN_RATE_EUR`, `TOMAN_RATE_USD`, `TOMAN_RATE_JPY`; no live exchange-rate call.

## 3. Non-goals
- No migration to Next.js/Supabase.
- No payment, shipping, or order implementation (F-024 remains separate).
- Discount fields are added in Phase 2 only; no promotions engine or coupon system.
- No external chatbot training or data retention beyond request-scoped context.

## 4. Requirements
- **FR-029-001:** All new UI must keep RTL, Vazirmatn, and existing `data-test` selectors.
- **FR-029-002:** Skeleton states must exist for catalog and seller dashboards.
- **FR-029-003:** Dark mode must persist and not break contrast.
- **FR-029-004:** AI keys must never reach frontend bundles or logs.
- **FR-029-005:** All existing backend/frontend/E2E tests remain green.

## 5. Acceptance criteria
1. Each phase has TDD evidence and passes its test suite.
2. Build passes after every phase.
3. ADR-0007 approved before Phase 3 code.
4. No existing test weakened or removed.
