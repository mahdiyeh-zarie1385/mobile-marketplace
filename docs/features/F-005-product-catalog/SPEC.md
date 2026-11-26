# Feature Specification — F-005 Product Catalog, Search & Filter

- Status: Approved
- Owner: AI agent / product owner
- Related backlog item: `F-005` (public catalog). The former Deferred item is replaced; overlapping `F-007` is Deferred/superseded by this feature.
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0004-money-model.md`

## 1. Problem and objective

Buyers need to discover products without authenticating. This feature adds a read-only public product catalog with keyword search (title/description), filters (category, price range), and pagination. It builds on F-004 seller-owned product CRUD and never exposes archived products or seller account data.

## 2. Actors and permissions

- **Public visitor / buyer:** may browse the catalog and search/filter; cannot modify catalog data.
- **Seller:** their active products appear in the catalog; seller CRUD endpoints remain unchanged and owner-scoped (F-004).
- **Administrator:** moderation out of scope (F-015).
- **Forbidden:** unauthenticated writes; exposure of archived products, seller contact info, password hashes, or other private data.

## 3. User journeys

### Primary: browse and find a product
1. Visitor opens `/products`.
2. Catalog shows a grid of active products with title, image, price/currency, category, stock status, and seller shop name.
3. Visitor types a search term; results update after submit (or debounced input).
4. Visitor filters by category and min/max price; results reflect all active filters.
5. Visitor moves between pages; total result count and page state remain visible.
6. Visitor opens a product detail view (public, read-only).

### Alternative and failure paths
- No matches: show a clear empty state with a "clear filters" action.
- Invalid price filter (negative, excess decimals, min > max): HTTP 422 with `VALIDATION_ERROR`; safe inputs preserved.
- Page beyond the last page: empty page with correct total, not an error.
- API failure: error state with retry.
- Archived product slugs/ids: HTTP 404.

## 4. Scope

### In scope
- Public read-only catalog endpoints with search, filters, and pagination.
- Domain query object and repository query method.
- Vue catalog page with search bar, filters, product grid, pagination, loading/empty/error states.
- Public product detail page/endpoint.
- pytest and Vitest tests written before implementation.

### Out of scope
- Product variants, SKUs, comparison, cart, and orders.
- Seller profile management (F-003) and seller CRUD (F-004).
- Full-text search engine, fuzzy matching, and ranking.
- Image upload; images remain URLs.
- Admin moderation and featured/sponsored listings.

## 5. Functional requirements

- **FR-CAT-001 (Must):** A public visitor shall list active products without authentication.
- **FR-CAT-002 (Must):** The system shall support case-insensitive keyword search over title and description.
- **FR-CAT-003 (Must):** The system shall support filtering by exact category.
- **FR-CAT-004 (Must):** The system shall support filtering by minimum and maximum price.
- **FR-CAT-005 (Must):** The system shall support 1-based pagination with a bounded page size.
- **FR-CAT-006 (Must):** The response shall include `items`, `total`, `page`, and `page_size`.
- **FR-CAT-007 (Must):** Archived products shall never appear.
- **FR-CAT-008 (Must):** Only published seller profiles' products shall appear.
- **FR-CAT-009 (Must):** The public response shall use an explicit allow-list schema with no seller account data.
- **FR-CAT-010 (Must):** Invalid filter values shall return HTTP 422 with `VALIDATION_ERROR`.
- **FR-CAT-011 (Must):** A public product detail endpoint shall return one active product or 404.
- **FR-CAT-012 (Should):** Frontend shall debounce search and reflect all active filters in the UI.

## 6. Business rules and invariants

- **BR-CAT-001:** Search matches are case-insensitive literal substrings; `%` and `_` in user input are escaped, not treated as wildcards.
- **BR-CAT-002:** Price filters are decimal strings parsed to integer minor units; no binary floating point (ADR-0004).
- **BR-CAT-003:** When a price filter is used, a `currency` filter must be supplied; products in other currencies are excluded. Without a price filter, all currencies may be shown.
- **BR-CAT-004:** `min_price <= max_price`; otherwise validation fails.
- **BR-CAT-005:** `page >= 1`; `1 <= page_size <= 100`.
- **BR-CAT-006:** Default ordering is newest first (`created_at DESC`), then id for stable pagination.
- **BR-CAT-007:** Catalog reads never mutate state and never acquire write locks.
- **BR-CAT-008:** Displayed stock is advisory; availability is revalidated at order time (F-010).

## 7. UX/API behavior

### Pages
- `/products`: search input, category filter, min/max price, currency selector, product grid, pagination controls, loading/empty/error states, clear-filters action.
- `/products/:id`: public product detail with title, description, price/currency, stock status, category, images, and seller shop name.

### API endpoints (under `/api/v1`)
- `GET /catalog/products?q=&category=&min_price=&max_price=&currency=&page=&page_size=`
- `GET /catalog/products/{product_id}`

Seller-scoped `GET /products/{product_id}` from F-004 remains unchanged.

### Error envelope
Stable envelope. Codes: `VALIDATION_ERROR`, `PRODUCT_NOT_FOUND`.

## 8. Data impact

- No schema change; reuses `products` and `seller_profiles` tables from F-004/F-003.
- New read-only repository query method on the catalog port.
- Indexes on `products(status, created_at)`, `products(category)`, and seller profile status are recommended; add a migration only if profiling shows a need (no migration in this feature).

## 9. Security and privacy

- Endpoints are unauthenticated but read-only.
- Response schema allows only public product fields plus seller `shop_name`; no emails, contact info, user ids, or seller profile ids.
- Search input is parameterized/escaped; no raw SQL interpolation.
- Rate limiting for public search endpoints is a production-hardening follow-up (F-019) unless already present at the gateway.

## 10. Edge cases

- Search term with leading/trailing whitespace, `%`, `_`, quotes, Unicode.
- Empty search term behaves as no search.
- Category with different case: exact match after normalization (trim/lower) or exact stored value — proposed normalization to lower.
- Price filter with zero or negative values, too many decimals, min > max.
- Price filter without currency: HTTP 422.
- Page beyond last page; page_size at boundaries.
- Product whose seller profile was archived/unpublished: excluded.
- Concurrent catalog reads during seller edits: eventually consistent, no locks.

## 11. Acceptance criteria

1. **Given** active products, **when** an anonymous visitor lists the catalog, **then** active products from published sellers are returned with public fields only.
2. **Given** a keyword, **when** searching, **then** products with a case-insensitive title/description substring match are returned.
3. **Given** a category filter, **when** applied, **then** only matching products are returned.
4. **Given** min/max price plus currency, **when** applied, **then** only products in that currency within the minor-unit range are returned.
5. **Given** invalid filters, **when** submitted, **then** HTTP 422 `VALIDATION_ERROR` is returned.
6. **Given** pagination parameters, **when** applied, **then** the correct page and total are returned.
7. **Given** an archived product or unpublished seller, **when** the catalog is listed, **then** it is absent.
8. **Given** a public detail request for an active product, **when** fetched, **then** public fields are returned; otherwise 404.
9. Vue catalog page tests pass for search, filters, grid, pagination, empty, and error states.
10. Backend tests pass on SQLite; PostgreSQL verification flagged if unavailable.

## 12. Test strategy

- **Unit:** query object normalization/validation, price parsing, search escaping.
- **Integration:** repository query on SQLite; API tests anonymous access, filters, pagination, public field allow-list.
- **Contract:** OpenAPI contains public catalog paths.
- **Frontend:** Vitest component tests for catalog page with mocked API.
- **PostgreSQL:** query behavior and indexing verification when available.

## 13. Dependencies and resolved decisions

- **D-1:** Feature ID is `F-005`; overlapping `F-007` is Deferred/superseded and downstream dependencies are repointed.
- **D-2:** Public read-only endpoints live at `/api/v1/catalog/products` and `/api/v1/catalog/products/{id}`; F-004 seller CRUD endpoints stay private.
- **D-3:** Price filters require a `currency` query parameter; products in other currencies are excluded (ADR-0004).
- **D-4:** Only active products from published seller profiles are visible.
- **D-5:** Search is a case-insensitive literal substring with `%` and `_` escaped; no new search infrastructure in this increment.

## 14. Definition of Ready

- [x] Task-List entry with final unique ID exists (`F-005`).
- [x] This SPEC and `PLAN.md` are reviewed and approved.
- [x] Acceptance criteria are testable.
- [x] Dependencies and non-goals are explicit.
- [x] Data/API/security implications are identified.
- [x] No new ADR required (see PLAN).
- [x] Test strategy defined, including PostgreSQL verification note.
