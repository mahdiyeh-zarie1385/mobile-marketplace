# Implementation Plan — F-004 Product Management (CRUD)

- Status: Done (2026-11-27)
- Related SPEC: `SPEC.md`
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0004-money-model.md`, `docs/adr/0005-authentication-strategy.md`

## 1. Implementation approach

Add a `catalog` domain module inside the modular monolith with domain entities/value objects, use cases, ports, and a SQLAlchemy adapter. Reuse F-002 auth and F-003 seller-profile ownership. FastAPI routers handle only HTTP concerns; Vue pages use a typed API client.

**ADR decision:** no new ADR is required. ADR-0001 covers module boundaries, ADR-0002 the database strategy, ADR-0004 the money representation, and ADR-0005 authentication. A future ADR is required if inventory is normalized into a separate aggregate in F-006.

## 2. Ordered tasks (TDD: Red → Green → Refactor)

### Step 0 — Intake
- Files: `Task-List.md`, `SPEC.md`, `PLAN.md`. ID resolved as `F-004`; decisions D-1..D-5 applied.

### Step 1 — Product domain and money parsing
- Files: `backend/app/modules/catalog/domain/{product,value_objects,errors}.py`, `backend/tests/unit/test_product_value_objects.py`.
- Red tests: title/description/category limits; decimal-string price → integer minor units; rounding rejection; currency normalization/validation; non-negative integer stock; image URL validation and count limit; archive state.
- Green: implement value objects and `Product` entity.
- Refactor: centralize constants.

### Step 2 — Repository port and SQLAlchemy adapter
- Files: `backend/app/modules/catalog/ports/product_repository.py`, `backend/app/modules/catalog/infrastructure/sqlalchemy_product_repository.py`, `backend/app/infrastructure/database.py`, `backend/migrations/versions/0003_create_products.py`, `backend/tests/integration/test_product_repository.py`.
- Red tests: add/find/list by seller; ownership scoping; archived exclusion; non-negative stock constraint; public/API projection excludes other sellers.
- Green: model, migration, repository.
- Refactor: typed mappings.

### Step 3 — Use cases
- Files: `backend/app/modules/catalog/application/{create_product,update_product,archive_product,list_products}.py`, `backend/tests/unit/test_product_use_cases.py`.
- Red tests: create with owner id; update preserves owner/created/slug-equivalent identity; archive is soft; list only own active products; cross-seller access denied.
- Green: implement with fake repository.
- Refactor: shared ownership helper.

### Step 4 — API layer and dependency wiring
- Files: `backend/app/api/v1/products.py`, schemas, `dependencies.py`, `main.py`, `backend/tests/integration/test_products_api.py`, contract test update.
- Red tests: 201 create, 401 anonymous, 403 buyer/other seller, 404 unknown/archived, 200 paginated list, 204 delete, 422 validation, OpenAPI paths.
- Green: routers, Pydantic schemas, seller-profile ownership dependency.
- Refactor: keep routers thin.

### Step 5 — Vue pages and tests (tests first)
- Files: `frontend/tests/product/{list,form}.spec.ts`, then `frontend/src/modules/catalog/pages/{ProductListPage.vue,ProductFormPage.vue}`, `frontend/src/modules/catalog/api.ts`, `frontend/src/modules/catalog/types.ts`, router updates.
- Red tests: list shows only own products with empty state; add/edit validation and submission; delete requires confirmation and calls API; error mapping.
- Green: implement with `<script setup>` + TypeScript.
- Refactor: shared form/error logic.

### Step 6 — Documentation and backlog
- Update `Task-List.md`, this PLAN, and evidence.

## 3. Database and migration plan

- Revision `0003_create_products`: `products` table with `seller_profile_id` FK to `seller_profiles.id`, integer `price_minor_units`, `currency`, integer `stock_quantity` with non-negative CHECK, JSON `images`, `status`, timestamps, indexes on seller/status/category.
- Rollback drops only `products`.
- Validate upgrade/downgrade on SQLite; PostgreSQL validation required before release.

## 4. API and frontend plan

- Endpoints: `POST /api/v1/products`, `GET /api/v1/sellers/me/products`, `GET /api/v1/products/{product_id}`, `PUT /api/v1/products/{product_id}`, `DELETE /api/v1/products/{product_id}`.
- Money API fields: `price` as decimal string + `currency` as ISO 4217 code; stored as integer minor units.
- Frontend routes `/seller/products`, `/seller/products/new`, `/seller/products/:id/edit`.
- Required UI states: loading, empty, validation error, server error, success, retry, delete confirmation.

## 5. Test plan

- Unit: value objects, money conversion, use cases.
- Integration: repository and API with dependency overrides; ownership boundaries.
- Contract: OpenAPI paths.
- Frontend: Vitest component tests.
- PostgreSQL: constraints/migration validation when available.

## 6. Observability and operations

- Structured logs with correlation IDs; never log secrets or personal data.
- Metrics: product create/update/archive counts, 403/404 counts.
- No new background work.

## 7. Risks and mitigations

- Money correctness: integer minor units and explicit conversion tests (ADR-0004).
- Stock duplication with future inventory module: documented as F-006 normalization work.
- Ownership leaks: seller-profile-derived owner id, integration security tests.
- SQLite/PostgreSQL differences: PostgreSQL verification flagged as release gate.

## 8. Rollout and rollback

- Additive table and routes only.
- Rollback: remove routes/pages and drop `products` via a new migration.

## 9. Completion checklist

- [x] ID conflict resolved and Task-List updated (F-004 active; F-005 deferred; downstream dependencies repointed).
- [x] SPEC/PLAN approved before implementation.
- [x] Acceptance criteria pass.
- [x] Red tests demonstrated before Green implementation (backend 4 collection errors; frontend 2 unresolved imports).
- [x] Unit and integration tests pass (107 backend tests).
- [ ] PostgreSQL constraint/migration verification — **not executed: `psql` unavailable and no `DATABASE_URL` set.** Must run before release.
- [x] Type checks/build pass (`vue-tsc --noEmit` and `vite build`); no backend linter/mypy configured yet (F-001 follow-up).
- [x] Migration reviewed; upgrade → downgrade → upgrade verified on SQLite through revisions 0001 → 0003.
- [x] Security/privacy review complete: seller-profile-derived ownership, buyer writes denied, archived products not addressable, integer minor-unit money.
- [x] Frontend tests pass (25 Vitest tests).
- [x] PLAN and Task-List updated.

## 10. Known limitations and follow-ups

- PostgreSQL verification is still required for the non-negative stock CHECK constraint, foreign key, and migration 0003.
- `stock_quantity` is a product-level field until F-006 introduces an inventory aggregate; concurrent stock decrement is NOT yet safe for orders (F-010).
- No product variants, SKUs, taxonomy management, image upload, or public storefront grid yet (F-007 onward).
- Archived products cannot be restored through a user-facing action in this increment.
- Optimistic locking is not implemented; concurrent edits are last-write-wins.
- Playwright E2E journeys were not added; Vitest component coverage is in place.
