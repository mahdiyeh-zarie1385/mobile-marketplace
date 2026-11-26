# Feature Specification — F-004 Product Management (CRUD)

- Status: Approved
- Owner: AI agent / product owner
- Related backlog item: `F-004` (Product Management CRUD). The old Deferred duplicate is replaced; overlapping `F-005` is Deferred/superseded by this feature.
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0004-money-model.md`, `docs/adr/0005-authentication-strategy.md`

## 1. Problem and objective

Sellers need to manage their catalogue: create product listings, edit them, remove them, and see a list of their own products. Each listing carries a title, description, price, stock quantity, category, and images. This feature establishes seller-owned product CRUD with exact money arithmetic and owner-only writes; public discovery/detail remains a later feature.

## 2. Actors and permissions

- **Seller:** an authenticated user with a `seller` role and an existing seller profile. May create, edit, archive, and list only their own products.
- **Buyer / public visitor:** cannot create, edit, or archive products. Public product browsing is out of scope here (F-005/F-007).
- **Administrator:** moderation out of scope (F-015).
- **Forbidden:** anonymous writes; writes to another seller's product; negative stock; floating-point money; implicit currency.

## 3. User journeys

### Primary: seller adds a product
1. Seller signs in and opens the product management page.
2. Seller enters title, description, price as a decimal string, currency, stock quantity, category, and image URLs.
3. Frontend validates for usability; backend validates authoritatively.
4. Backend creates the product owned by the seller's profile.
5. Frontend shows a success state and the product appears in the seller's list.

### Primary: seller edits a product
1. Seller opens the edit form for one of their products.
2. Seller changes allowed fields and submits.
3. Backend verifies ownership, validates, and persists atomically.
4. Frontend shows the updated row.

### Primary: seller removes a product
1. Seller selects delete on one of their products.
2. Frontend asks for confirmation.
3. Backend archives the product (soft delete); it disappears from the seller's active list.

### Alternative and failure paths
- Buyer attempts write: HTTP 403 `PRODUCT_FORBIDDEN`.
- Unknown or archived product id: HTTP 404 `PRODUCT_NOT_FOUND`.
- Duplicate product id from retry: idempotency is not in scope; client should avoid resubmitting (documented).
- Validation failure: HTTP 422 with stable `VALIDATION_ERROR` and field errors.
- Lost connection: frontend retry state; safe values preserved.

## 4. Scope

### In scope
- `products` table and Alembic migration.
- Domain validation: title, description, price/currency, non-negative stock, category, image URLs.
- Use cases: create, update, archive, list own products, get own product by id.
- Ports and SQLAlchemy adapter for product persistence.
- FastAPI endpoints under `/api/v1/products` and `/api/v1/sellers/me/products`.
- Vue pages: product list, add, edit, delete confirmation.
- pytest and Vitest tests written before implementation.

### Out of scope
- Public storefront product grid, search, filters, comparison, cart, and orders.
- Product variants (color/model), SKUs, and categories taxonomy management.
- Image upload/storage; images are validated URL strings only.
- Inventory adjustments, low-stock alerts, and reservation logic (F-006).
- Admin approval/moderation of listings (F-015).

## 5. Functional requirements

- **FR-PRD-001 (Must):** An authenticated seller with a profile shall create a product they own.
- **FR-PRD-002 (Must):** A product shall contain `title`, `description`, `price`, `currency`, `stock_quantity`, `category`, and `images`.
- **FR-PRD-003 (Must):** `price` shall be accepted as a decimal string and stored as integer minor units with an ISO 4217 currency code (ADR-0004).
- **FR-PRD-004 (Must):** `stock_quantity` shall be a non-negative integer.
- **FR-PRD-005 (Must):** A seller shall list, read, update, and archive only their own products.
- **FR-PRD-006 (Must):** Updating a product shall not change its owner or creation timestamp.
- **FR-PRD-007 (Must):** Deleting a product shall archive it (soft delete) rather than remove the row.
- **FR-PRD-008 (Must):** Archived products shall be excluded from the seller's active list and from updates.
- **FR-PRD-009 (Must):** Unauthenticated writes shall return HTTP 401; seller-only violations shall return HTTP 403.
- **FR-PRD-010 (Must):** Unknown or archived product access shall return HTTP 404 with `PRODUCT_NOT_FOUND`.
- **FR-PRD-011 (Must):** API responses shall never expose another seller's products or internal seller account data.
- **FR-PRD-012 (Should):** Frontend shall validate inputs for usability while treating backend validation as authoritative.
- **FR-PRD-013 (Should):** Delete action shall require explicit confirmation in the UI.

## 6. Business rules and invariants

- **BR-PRD-001:** A product belongs to exactly one seller profile (`seller_profile_id`).
- **BR-PRD-002:** Price is stored as integer minor units plus currency; no binary floating point at any layer.
- **BR-PRD-003:** A `CHECK` constraint prevents negative stock.
- **BR-PRD-004:** `title` is 2–200 characters; `description` is 0–5000 characters; `category` is 2–80 characters.
- **BR-PRD-005:** `images` is a list of at most 8 HTTPS/HTTP URL strings, each at most 500 characters.
- **BR-PRD-006:** `status` is `active` or `archived`; new products start `active`.
- **BR-PRD-007:** Archival is reversible only by a future explicit feature; no hard delete is exposed.
- **BR-PRD-008:** Ownership is derived from the authenticated user's seller profile, never from client input.
- **BR-PRD-009:** Product creation does not create inventory records; stock is a simple quantity field until F-006.

## 7. UX/API behavior

### Pages
- `/seller/products`: list of own active products with edit/delete actions and empty state.
- `/seller/products/new`: add form.
- `/seller/products/:id/edit`: edit form.
- Delete confirmation dialog/inline confirmation before archiving.

### API endpoints (under `/api/v1`)
- `POST /products` → `201` with created product.
- `GET /sellers/me/products` → `200` paginated list of own active products.
- `GET /products/{product_id}` → `200` own product detail (owner-only in this increment).
- `PUT /products/{product_id}` → `200` with updated product.
- `DELETE /products/{product_id}` → `204` (archived).

### Error envelope
Same stable envelope as earlier features. Codes: `PRODUCT_FORBIDDEN`, `PRODUCT_NOT_FOUND`, `VALIDATION_ERROR`, `AUTH_INVALID_TOKEN`.

## 8. Data impact

- New `products` table: `id` (UUID), `seller_profile_id` (UUID FK), `title`, `description`, `price_minor_units` (integer), `currency` (ISO 4217 string), `stock_quantity` (integer, non-negative), `category`, `images` (JSON), `status`, `created_at`, `updated_at`.
- New Alembic revision `0003_create_products.py`; rollback drops only this table.
- No change to `users` or `seller_profiles`.
- Existing order snapshots are unaffected (no orders exist yet).

## 9. Security and privacy

- All endpoints require a verified JWT; all writes verify that the product's seller profile belongs to the authenticated user.
- Public product detail is deliberately out of scope; the endpoint is owner-only to avoid accidental data exposure.
- Responses use explicit Pydantic schemas; no ORM objects.
- Image URLs are validated as strings but are not fetched server-side in this feature.
- No secrets or personal data in logs.

## 10. Edge cases

- Price with more decimal places than the currency supports (for example `10.999` for EUR): rejected.
- Zero price: allowed only if product is explicitly marked free? **Proposed:** price must be > 0; free products are out of scope.
- Negative or fractional stock: rejected.
- Currency lowercase or unknown format: normalized to uppercase and validated as 3 letters.
- More than 8 images, empty string URLs, non-http schemes: rejected.
- Concurrent updates to the same product: last-write-wins with updated timestamp; no optimistic locking in this increment.
- Archived product update/delete: HTTP 404.
- Buyer with no seller profile: HTTP 403 on writes.
- Pagination boundaries: page beyond end returns empty list, not error.

## 11. Acceptance criteria

1. **Given** a seller with a profile, **when** a valid product is submitted, **then** it is created with integer minor-unit price and `active` status.
2. **Given** a seller, **when** they list their products, **then** only their own active products are returned, paginated.
3. **Given** a seller, **when** they update their own product, **then** fields change while owner and created timestamp stay the same.
4. **Given** a seller, **when** they archive their product, **then** it is excluded from the list and later reads/updates return 404.
5. **Given** a buyer, **when** they attempt any write, **then** HTTP 403 `PRODUCT_FORBIDDEN` is returned.
6. **Given** an unauthenticated request, **when** a write is attempted, **then** HTTP 401 is returned.
7. **Given** invalid price/stock/images, **when** submitted, **then** HTTP 422 `VALIDATION_ERROR` is returned.
8. **Given** another seller's product id, **when** accessed, **then** HTTP 404 or 403 without exposing the product.
9. Vue list/add/edit/delete tests pass, including confirmation on delete.
10. Backend tests pass on SQLite; PostgreSQL verification flagged if unavailable.
11. Migration upgrades and downgrades cleanly.

## 12. Test strategy

- **Unit:** money parsing/rounding, validation, use cases with fakes.
- **Integration:** SQLAlchemy store on SQLite; API with dependency overrides; ownership and role boundaries.
- **Contract:** OpenAPI contains product endpoints.
- **Frontend:** Vitest component tests for list, add, edit, delete confirmation.
- **PostgreSQL:** constraints/migration validation when available.

## 13. Dependencies and resolved decisions

- **D-1:** Feature ID is `F-004`. Overlapping `F-005` is Deferred/superseded; downstream tasks now depend on `F-004`.
- **D-2:** Money API accepts `price` as a decimal string plus an ISO 4217 `currency`; storage is integer minor units (ADR-0004).
- **D-3:** `stock_quantity` lives on the product with a non-negative constraint; normalization into an inventory aggregate is F-006 work.
- **D-4:** Deletion is a soft archive (`status = archived`); no hard delete is exposed.
- **D-5:** `images` is a list of at most 8 validated HTTP(S) URL strings.

## 14. Definition of Ready

- [x] Task-List entry with final unique ID exists (`F-004`).
- [x] This SPEC and `PLAN.md` are reviewed and approved.
- [x] Acceptance criteria are testable.
- [x] Dependencies and non-goals are explicit.
- [x] Data/API/security implications are identified.
- [x] ADR review complete; no new ADR required (see PLAN).
- [x] Test strategy defined, including PostgreSQL verification note.
