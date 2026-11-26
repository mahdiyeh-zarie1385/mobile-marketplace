# Implementation Plan — F-003 Seller Profile & Storefront

- Status: Done (2026-11-26)
- Related SPEC: `SPEC.md`
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0005-authentication-strategy.md`

## 1. Implementation approach

Add a `sellers` domain module inside the existing modular monolith: domain entities/value objects, application use cases, ports, and a SQLAlchemy adapter. FastAPI routers handle only HTTP parsing, auth context, and response mapping. Vue pages use the existing typed API client and Pinia; the public storefront requires no auth state.

**ADR decision:** no new ADR is required. This feature adds a module and a table within the boundaries already accepted in ADR-0001, uses the SQLite/PostgreSQL strategy from ADR-0002, and reuses the JWT bearer strategy from ADR-0005. If seller onboarding later introduces approval workflows or payouts, a new ADR will be written at that time.

## 2. Ordered tasks (TDD: Red → Green → Refactor)

### Step 0 — Intake
- Files: `Task-List.md`, `docs/features/F-003-seller-profile/SPEC.md`, `PLAN.md`.
- ID resolved as `F-003`; folder name is final. RBAC moved to `F-020`, duplicate `F-004` deferred.

### Step 1 — Seller domain and slug generation
- Files: `backend/app/modules/sellers/domain/{seller_profile,value_objects,errors}.py`, `backend/tests/unit/test_seller_value_objects.py`.
- Red tests: name/shop_name/bio length rules; contact-info validation; slug normalization; unique suffix generation; immutable slug.
- Green: implement value objects and `SellerProfile` entity.
- Refactor: centralize validation constants.

### Step 2 — Repository port and SQLAlchemy adapter
- Files: `backend/app/modules/sellers/ports/seller_repository.py`, `backend/app/modules/sellers/infrastructure/sqlalchemy_seller_repository.py`, `backend/app/infrastructure/database.py`, `backend/migrations/versions/0002_create_seller_profiles.py`, `backend/tests/integration/test_seller_repository.py`.
- Red tests: add/find by user id and slug; duplicate user id rejected; duplicate slug collision path; public projection excludes private fields.
- Green: SQLAlchemy model, Alembic migration, repository.
- Refactor: typed mappings and explicit transactions.

### Step 3 — Use cases
- Files: `backend/app/modules/sellers/application/{create_seller_profile,update_seller_profile,get_seller_profile}.py`, `backend/tests/unit/test_seller_use_cases.py`.
- Red tests: create grants seller role; duplicate create rejected; update preserves slug and ownership; get by slug returns public projection only; get own returns 404-equivalent when absent.
- Green: implement use cases with fake repository and fake user-role updater.
- Refactor: shared ownership check helper.

### Step 4 — API layer and dependency wiring
- Files: `backend/app/api/v1/sellers.py`, `backend/app/api/v1/schemas.py`, `backend/app/api/v1/mappers.py`, `backend/app/api/dependencies.py`, `backend/app/main.py`, `backend/tests/integration/test_sellers_api.py`, `backend/tests/contract/test_openapi.py`.
- Red tests: 201 create, 409 duplicate, 401 anonymous, 404 cross-user update, 200 public by slug, 404 unknown slug, OpenAPI paths, stable error codes.
- Green: routers, Pydantic schemas, auth dependencies, role-grant adapter.
- Refactor: keep routers thin.

### Step 5 — Vue pages and tests (tests first)
- Files: `frontend/tests/seller/{edit.spec.ts,storefront.spec.ts}`, then `frontend/src/modules/sellers/pages/{SellerProfileEditPage.vue,SellerStorefrontPage.vue}`, `frontend/src/modules/sellers/api.ts`, `frontend/src/router/index.ts`.
- Red tests: edit-form validation, success state, error mapping; storefront renders name/shop name/bio/contact and products placeholder.
- Green: implement with `<script setup>` + TypeScript and typed client.
- Refactor: shared error mapping.

### Step 6 — Documentation and backlog
- Update `Task-List.md`, this PLAN, and acceptance evidence.

## 3. Database and migration plan

- Revision `0002_create_seller_profiles`: `seller_profiles` with UUID `id`, unique `user_id` FK, `name`, `shop_name`, unique indexed `slug`, `bio`, JSON `contact_info`, `status`, timestamps.
- Role grant updates the existing `users.roles` JSON column in the same transaction as profile creation; no schema change to `users`.
- Rollback: drop `seller_profiles`; role grants are not reversed by the downgrade (documented limitation).
- Validate upgrade/downgrade on SQLite; PostgreSQL validation required before release.

## 4. API and frontend plan

- Endpoints: `POST /api/v1/sellers/me`, `GET /api/v1/sellers/me`, `PUT /api/v1/sellers/me`, `GET /api/v1/sellers/{slug}`.
- Public schema allow-lists fields; no user account or token data.
- Frontend routes `/sellers/me/edit` (authenticated UX guard) and `/sellers/:slug` (public).
- Required UI states: loading, empty (no profile yet), validation error, server error, success, retry.

## 5. Test plan

- Unit: value objects, slug generation, use cases.
- Integration: repository, API with dependency overrides, role-grant side effect.
- Contract: OpenAPI paths and schemas.
- Security: anonymous access denial, cross-seller update denial, public field allow-list.
- Frontend: Vitest component tests for edit and storefront pages.
- PostgreSQL: unique constraints and migration validation when a PostgreSQL instance is available.

## 6. Observability and operations

- Structured logs with request/correlation IDs; never log contact info needlessly.
- Metrics: seller profile creations, updates, public storefront reads, 409/404 counts.
- No new background work.

## 7. Risks and mitigations

- Role snapshot in JWT: newly granted `seller` role appears at next login; ownership checks do not depend on the role claim.
- Slug collisions: deterministic suffix, immutable slug after creation.
- Contact-info privacy: explicit seller-published fields only; no implicit account email.
- In-memory/test DB differences: PostgreSQL verification flagged as a release gate.

## 8. Rollout and rollback

- Additive only: new table and routes. No destructive migration.
- Rollback: remove routes/pages and drop the table via a new migration if deployed.

## 9. Completion checklist

- [x] ID conflict resolved and Task-List updated (F-003; RBAC moved to F-020; F-004 deferred).
- [x] SPEC/PLAN approved before implementation.
- [x] Acceptance criteria pass (with the documented `/me` cross-user 404 refinement).
- [x] Red tests demonstrated before Green implementation (backend 3 collection errors; frontend 2 unresolved imports).
- [x] Unit and integration tests pass (75 backend tests).
- [ ] PostgreSQL constraint/migration verification — **not executed: `psql` unavailable and no `DATABASE_URL` set.** Must run before release.
- [x] Type checks/build pass (`vue-tsc --noEmit` and `vite build`); no backend linter/mypy configured yet (F-001 follow-up).
- [x] Migration reviewed; upgrade → downgrade → upgrade verified on SQLite through revisions 0001 → 0002.
- [x] Security/privacy review complete: owner-scoped writes, anonymous reads only via public allow-listed schema, no user data leakage, atomic role grant.
- [x] Frontend tests pass (17 Vitest tests).
- [x] PLAN and Task-List updated.

## 10. Known limitations and follow-ups

- PostgreSQL was not available locally; re-verify unique constraints and migration 0002 against PostgreSQL before release (per ADR-0002).
- The `seller` role is granted in the database with profile creation, but existing JWT tokens keep their original claims until the next login. Ownership checks use the token-derived user id, so this does not grant or deny access incorrectly.
- Admin approval/moderation of seller profiles, logo upload, and product grids are deferred to later features.
- Playwright E2E journeys for seller onboarding and public storefront were not added; Vitest component coverage is in place.
- The former RBAC task is tracked as F-020 and must be implemented before explicit resource-id authorization endpoints exist.
