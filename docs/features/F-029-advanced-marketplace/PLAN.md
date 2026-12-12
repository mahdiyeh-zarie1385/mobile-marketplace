# Implementation Plan — F-029 Advanced Marketplace Upgrade

- Status: Approved — In Progress (Phase 1)
- Related SPEC: `SPEC.md`
- Related ADR: `docs/adr/0007-ai-integrations.md` (draft)

## Ordered phases (TDD per phase)

### Phase 1 — UI/UX — DONE (2026-12-11)
- 4 new tests (theme store, navbar toggle, catalog skeleton, seller skeleton) observed Red, then Green.
- 65 frontend tests pass; build clean.

1. Write tests for skeleton presence, dark-mode toggle, and responsive classes (Red).
2. Add `SkeletonCard.vue`, dark-mode store/composable, CSS tokens, transitions (Green).
3. Run Vitest + build.

### Phase 2 — Marketplace — DONE (2026-12-11)
- Toast store/host tests, discount unit test, catalog discount/load-more tests written first (Red) then Green.
- Backend 155 tests pass; frontend 69 tests pass; migration 0005 verified; build clean.

1. Tests for debounced search, load-more pagination, toast store/component (Red).
2. Add Alembic migration for `discount_price` / `discount_currency`, extend catalog API/filters, add toast host in App.vue, wire actions (Green).
3. Run Vitest + build.

### Phase 3 — AI — DONE (2026-12-12)
- Backend 163 tests pass; frontend 72 tests pass; build clean.
- Exact assistant system instruction covered by tests (real catalog, Tomans, discounts, out-of-stock honesty).


1. Backend tests for Gemini adapter port, description endpoint, chat endpoint, rate limit, key isolation (Red).
2. Implement adapter + routers; frontend button/widget (Green).
3. Run pytest + Vitest + build.

### Phase 4 — Hardening — DONE (2026-12-12)
- Backend 164 tests pass (added AI rate-limit security test); frontend 76 tests pass (4 SEO tests); build clean.
- Security review: server-side ownership/role checks, rate limits on auth/AI/checkout-sensitive paths, no API keys in bundles or OpenAPI, audit log for privileged transitions.
- SEO: router-driven title/meta, Product JSON-LD with honest availability.


1. Tests for SEO meta/JSON-LD and security headers/rate limits (Red).
2. Implement router SEO composable + review backend protections (Green).
3. Full suites + E2E where available.

## Risks
- Large scope: deliver phase-by-phase with checkpoints.
- AI cost/abuse: rate limits and bounded prompts in ADR-0007.
- No Supabase/Next.js: all work stays in Vue/FastAPI.
