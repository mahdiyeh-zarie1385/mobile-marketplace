# Implementation Plan — F-005 Product Catalog, Search & Filter

- Status: Done (2026-11-27)
- Related SPEC: `SPEC.md`
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0004-money-model.md`

## 1. Implementation approach

Extend the existing `catalog` module with a read-only public query path. Add a `CatalogQuery` value object, a use case, and repository methods for public listing/count/detail. FastAPI exposes new public endpoints under `/api/v1/catalog/products` so the F-004 seller-scoped CRUD endpoints remain private. Vue adds a public catalog page using a typed API client.

**ADR decision:** no new ADR is required. ADR-0001 covers module boundaries, ADR-0002 the database strategy, and ADR-0004 money representation. A full-text search engine or separate search service would require a new ADR; this increment uses parameterized `ILIKE`/case-insensitive filtering.

## 2. Ordered tasks (TDD: Red → Green → Refactor)

### Step 0 — Intake
- Files: `Task-List.md`, `SPEC.md`, `PLAN.md`. ID resolved as `F-005`; decisions D-1..D-5 applied.

### Step 1 — Query value object and validation
- Files: `backend/app/modules/catalog/domain/catalog_query.py`, `backend/tests/unit/test_catalog_query.py`.
- Red tests: keyword trimming/wildcard escaping; category normalization; price parsing to minor units; min<=max; currency required with price filters; pagination bounds; default ordering.
- Green: implement `CatalogQuery` with validation raising `ProductValidationError`.
- Refactor: centralize constants.

### Step 2 — Repository query methods
- Files: `backend/app/modules/catalog/ports/product_repository.py`, `backend/app/modules/catalog/infrastructure/sqlalchemy_product_repository.py`, `backend/tests/integration/test_catalog_repository.py`.
- Red tests: search by title/description; category filter; price range in one currency; archived exclusion; unpublished-seller exclusion; pagination and total; stable ordering.
- Green: implement `search_public(query)` and `count_public(query)` with joined seller-profile status.
- Refactor: shared filter builder for list/count.

### Step 3 — Use case and API
- Files: `backend/app/modules/catalog/application/search_catalog.py`, `backend/app/api/v1/catalog.py`, schemas, `dependencies.py`, `main.py`, `backend/tests/integration/test_catalog_api.py`, contract test update.
- Red tests: anonymous access; filters; pagination; public field allow-list; 404 detail; 422 invalid filters; OpenAPI paths.
- Green: implement use case, router, Pydantic schemas.
- Refactor: thin routers.

### Step 4 — Vue catalog page (tests first)
- Files: `frontend/tests/catalog/catalog.spec.ts`, then `frontend/src/modules/catalog/pages/ProductCatalogPage.vue`, `frontend/src/modules/catalog/pages/ProductDetailPage.vue`, API client additions, router routes.
- Red tests: search/filter state, grid rendering, pagination, empty/error states, detail page.
- Green: implement with `<script setup>` + TypeScript.
- Refactor: shared filter composable if needed.

### Step 5 — Documentation and backlog
- Update `Task-List.md`, PLAN, and evidence.

## 3. Database and migration plan

- No new migration. Reuse `products` (F-004) and `seller_profiles` (F-003).
- Use portable SQLAlchemy filters (`ILIKE` where supported, `LIKE` fallback via dialect behavior) and parameterized values.
- Add indexes only if needed after profiling; document any future index in an ADR/migration.

## 4. API and frontend plan

- `GET /api/v1/catalog/products` with query params `q`, `category`, `min_price`, `max_price`, `currency`, `page`, `page_size`.
- `GET /api/v1/catalog/products/{product_id}` public detail.
- Response items allow only id, title, description, price, currency, stock_quantity, category, images, shop_name, status-free public view.
- Frontend routes `/products` and `/products/:id`.

## 5. Test plan

- Unit: query validation/money parsing.
- Integration: repository search/filter/pagination on SQLite; API allow-list and error cases.
- Contract: OpenAPI paths.
- Frontend: Vitest component tests.
- PostgreSQL: query behavior verification when available.

## 6. Observability and operations

- Structured logs with request/correlation IDs; no personal data in search logs beyond the query term, which is redacted by default.
- Metrics: catalog read count, search term usage count (aggregated), 422 rate.
- No new background work.

## 7. Risks and mitigations

- Cross-currency price comparison: require currency with price filters (ADR-0004).
- Wildcard injection: escape `%` and `_` in search terms.
- Data exposure: explicit public schema, no seller account fields.
- SQLite/PostgreSQL case-insensitivity differences: test both where possible; PostgreSQL verification flagged.

## 8. Rollout and rollback

- Additive read-only endpoints and pages only.
- Rollback: remove routes/pages; no schema change.

## 9. Completion checklist

- [x] ID conflict resolved and Task-List updated (F-005 active; F-007 deferred; downstream dependencies repointed).
- [x] SPEC/PLAN approved before implementation.
- [x] Acceptance criteria pass.
- [x] Red tests demonstrated before Green implementation (backend 2 collection errors; frontend 1 unresolved import).
- [x] Unit and integration tests pass (131 backend tests).
- [ ] PostgreSQL verification — **not executed: `psql` unavailable and no `DATABASE_URL` set.** Re-run query/filter tests against PostgreSQL before release.
- [x] Type checks/build pass (`vue-tsc --noEmit` and `vite build`); no backend linter/mypy configured yet (F-001 follow-up).
- [x] No schema change in this feature.
- [x] Security/privacy review complete: anonymous read-only endpoints, public field allow-list, escaped search input, no seller account data.
- [x] Frontend tests pass (32 Vitest tests).
- [x] PLAN and Task-List updated.

## 10. Known limitations and follow-ups

- PostgreSQL verification of `ILIKE` escaping, case-insensitive filters, and query plans is still required (ADR-0002).
- Search is a literal substring, not full-text/ranked search; a search service would need a new ADR.
- Price filters require `currency`; cross-currency comparison is deliberately unsupported (ADR-0004).
- No database indexes were added; add them only after profiling under realistic catalog size.
- Public catalog endpoints are not rate-limited in application code; gateway/F-019 rate limiting is required before launch.
- Playwright E2E journeys were not added; Vitest component coverage is in place.
