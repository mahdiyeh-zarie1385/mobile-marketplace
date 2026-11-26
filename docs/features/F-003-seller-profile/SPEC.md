# Feature Specification — F-003 Seller Profile & Storefront

- Status: Approved
- Owner: AI agent / product owner
- Related backlog item: `F-003` (Seller Profile & Storefront). The former RBAC scope is preserved as `F-020`; the duplicate `F-004` seller-profile item is Deferred.
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0005-authentication-strategy.md`

## 1. Problem and objective

Buyers need a way to see who is selling an accessory and how to contact the seller. Sellers need a public storefront that presents their shop identity. This feature adds a seller profile with `name`, `bio`, `shop_name`, and `contact_info`, plus a public storefront page that shows that information and a clearly marked placeholder where products will appear once F-005 exists.

## 2. Actors and permissions

- **Authenticated active user:** may create and edit their own seller profile; may not create profiles for other users or edit another seller's profile.
- **Seller:** owns exactly one seller profile identified by their user id.
- **Buyer / public visitor:** may view any published seller profile by its public slug; may not create or modify profiles.
- **Administrator:** seller approval/moderation is out of scope here (deferred to F-015).
- **Forbidden:** anonymous profile creation; cross-user edits; duplicate profiles for one user; duplicate slugs.

## 3. User journeys

### Primary: seller creates a profile
1. Signed-in user opens the seller-profile form.
2. User enters display name, shop name, bio, and public contact information.
3. Frontend validates fields for usability; backend validates authoritatively.
4. Backend creates one profile owned by the authenticated user, derives a unique slug from the shop name, and grants the `seller` role to that user.
5. Backend returns the created profile; frontend shows a success state and a link to the public storefront.

### Primary: buyer views a storefront
1. Public visitor opens `/sellers/{slug}`.
2. Backend returns the published profile's public fields.
3. Frontend renders shop name, seller name, bio, and contact information.
4. A clearly labeled placeholder states that products will appear here when the catalog is available.

### Alternative and failure paths
- User already has a profile: HTTP 409 with `SELLER_PROFILE_ALREADY_EXISTS`.
- Slug collision: backend appends a short deterministic suffix; no 409 for slug collisions.
- Validation failure: HTTP 422 with stable `VALIDATION_ERROR` and field errors.
- Unauthenticated create/update: HTTP 401.
- Attempt to edit another seller's profile through `/sellers/me`: HTTP 404, because the endpoint is owner-scoped and must not reveal whether another profile exists. Explicit resource-id update endpoints are future work (F-020).
- Unknown slug: HTTP 404.
- Network failure: frontend retry state; safe form values preserved.

## 4. Scope

### In scope
- `seller_profiles` table and Alembic migration.
- Domain value objects/validation for name, shop name, bio, slug, and contact info.
- Application use cases: create own profile, update own profile, get own profile, get public profile by slug.
- Ports and SQLAlchemy adapter for seller-profile persistence.
- FastAPI endpoints under `/api/v1/sellers`.
- Vue 3 seller-profile edit page (authenticated) and public storefront page with product placeholder.
- pytest tests and Vitest tests written before implementation.

### Out of scope
- Product listings, categories, variants, prices, images, and inventory (F-005/F-006).
- Moderation/approval workflows (F-015).
- Logo upload, ratings/reviews, and seller subscriptions.
- Email verification enforcement changes from F-002.
- Real product grid on the storefront.

## 5. Functional requirements

- **FR-SEL-001 (Must):** An authenticated active user shall create exactly one seller profile.
- **FR-SEL-002 (Must):** A profile shall contain `name`, `shop_name`, `bio`, and `contact_info`.
- **FR-SEL-003 (Must):** `shop_name` shall be unique per seller and used to derive a public slug.
- **FR-SEL-004 (Must):** The system shall derive a URL-safe, unique slug from `shop_name` at creation and keep it immutable.
- **FR-SEL-005 (Must):** Creating a profile shall grant the `seller` role to the owning user in a single transaction.
- **FR-SEL-006 (Must):** A seller shall be able to update only their own profile's editable fields.
- **FR-SEL-007 (Must):** A public visitor shall be able to retrieve a published profile by slug without authentication.
- **FR-SEL-008 (Must):** The public response shall not expose private user data, password hashes, or tokens.
- **FR-SEL-009 (Must):** Duplicate profile creation for one user shall return HTTP 409 with `SELLER_PROFILE_ALREADY_EXISTS`.
- **FR-SEL-010 (Must):** Unknown slug shall return HTTP 404 with `SELLER_PROFILE_NOT_FOUND`.
- **FR-SEL-011 (Must):** Backend shall enforce ownership; UI guards are UX only.
- **FR-SEL-012 (Should):** Frontend shall validate inputs for usability and rely on backend validation as authoritative.
- **FR-SEL-013 (Should):** The storefront page shall render a labeled products placeholder.

## 6. Business rules and invariants

- **BR-SEL-001:** `user_id` on `seller_profiles` is unique; one user owns at most one profile.
- **BR-SEL-002:** Slug is unique across all profiles and immutable after creation.
- **BR-SEL-003:** `name` is 2–100 characters; `shop_name` is 2–100 characters; `bio` is 0–1000 characters.
- **BR-SEL-004:** `contact_info` is a JSON object with optional string fields `email`, `phone`, and `website`; at least one must be present; each value is at most 200 characters.
- **BR-SEL-005:** Public contact info is published intentionally by the seller; no private user email is implicitly exposed.
- **BR-SEL-006:** Profile creation and role grant happen atomically; a partial seller state is never persisted.
- **BR-SEL-007:** New profiles are published immediately in this increment; moderation is a later feature.
- **BR-SEL-008:** A role granted in the database becomes visible in JWT claims at the user's next login (F-002 tokens are snapshots).
- **BR-SEL-009:** Ownership checks use the authenticated user id from the verified token, never a client-supplied id.
- **BR-SEL-010:** Product display is a placeholder; no product data is fetched or invented.

## 7. UX/API behavior

### Pages
- `/sellers/me/edit`: authenticated form with name, shop name, bio, contact fields; validation, loading, success, error, and retry states; link to public storefront.
- `/sellers/{slug}`: public storefront showing shop name, seller name, bio, contact info, and a labeled "Products coming soon" placeholder.

### API endpoints (under `/api/v1`)
- `POST /sellers/me` → `201` with the created profile.
- `GET /sellers/me` → `200` with own profile; `404` if none.
- `PUT /sellers/me` → `200` with updated profile; ownership enforced from token.
- `GET /sellers/{slug}` → `200` with public fields only.

### Error envelope
Same stable envelope as F-002: `{ "error": { "code": "...", "message": "...", "field_errors": [] } }`.
Codes: `SELLER_PROFILE_ALREADY_EXISTS`, `SELLER_PROFILE_NOT_FOUND`, `VALIDATION_ERROR`, `AUTH_INVALID_TOKEN`. Cross-user access is denied with `SELLER_PROFILE_NOT_FOUND` to avoid existence disclosure.

## 8. Data impact

- New `seller_profiles` table: `id` (UUID), `user_id` (UUID, unique FK), `name`, `shop_name`, `slug` (unique, indexed), `bio`, `contact_info` (JSON), `status`, `created_at`, `updated_at`.
- New Alembic revision `0002_create_seller_profiles.py`; rollback drops only this table.
- Existing `users.roles` values change when a profile is created (add `seller`); no schema change to `users`.
- No effect on orders, inventory, or existing order snapshots.
- Deleting/deactivating a seller profile is out of scope; use `status` for future deactivation.

## 9. Security and privacy

- All create/update endpoints require a verified JWT and an active user.
- Ownership is enforced in the use case using the token-derived user id.
- Public response is an explicit schema; no ORM objects or user records are returned.
- Contact fields are seller-published and validated; no automatic disclosure of the account email.
- No secrets or tokens in logs or error messages.

## 10. Edge cases

- Shop names differing only by case/punctuation produce distinct but unique slugs.
- Concurrent profile creation by the same user: unique `user_id` constraint maps to HTTP 409.
- Slug collision with an existing seller: deterministic numeric suffix.
- Contact info with all empty strings or unknown keys: rejected.
- Very long bio, empty name/shop name, whitespace-only values: rejected.
- Expired token on create/update: HTTP 401.
- Unknown slug with odd characters: HTTP 404.
- User with `seller` role but no profile (role granted out of band): `GET /sellers/me` returns 404.

## 11. Acceptance criteria

1. **Given** an authenticated active user with no profile, **when** a valid profile is submitted, **then** one profile is created with a unique slug and the user's persisted roles include `seller`.
2. **Given** a user with a profile, **when** they submit another profile, **then** HTTP 409 `SELLER_PROFILE_ALREADY_EXISTS` is returned.
3. **Given** a seller, **when** they update their own profile, **then** editable fields change and the slug stays the same.
4. **Given** seller A with a profile, **when** another authenticated user calls `/sellers/me` to update, **then** HTTP 404 `SELLER_PROFILE_NOT_FOUND` is returned and no existence information leaks.
5. **Given** a public visitor, **when** they request an existing slug, **then** public fields are returned and no private user data appears.
6. **Given** an unknown slug, **when** requested, **then** HTTP 404 is returned.
7. **Given** an unauthenticated request, **when** create/update is attempted, **then** HTTP 401 is returned.
8. **Given** a shop name matching an existing slug, **when** a new profile is created, **then** a unique suffixed slug is produced.
9. **Given** a public storefront page, **when** opened, **then** seller info and a labeled products placeholder are visible.
10. Backend tests pass on SQLite; PostgreSQL-specific verification is flagged if unavailable.
11. Frontend Vitest tests for create/edit and public storefront pass.
12. Migration upgrades and downgrades cleanly.

## 12. Test strategy

- **Unit:** domain validation, slug generation, create/update/get use cases with fakes.
- **Integration:** SQLAlchemy repository on SQLite (unique user_id, unique slug); API via `TestClient` with dependency overrides.
- **Contract:** OpenAPI contains seller endpoints.
- **Security:** ownership boundaries, anonymous access, public response field allow-list.
- **Frontend:** Vitest component tests for the edit form and public storefront placeholder.
- **Concurrency:** unique constraints tested on SQLite; PostgreSQL re-verification required before release.

## 13. Dependencies and resolved decisions

- **D-1:** Feature ID is `F-003`. The previous RBAC scope is tracked as `F-020`; the duplicate `F-004` seller-profile item is Deferred.
- **D-2:** Seller onboarding is self-service. Any active authenticated user may create one profile; the backend grants the `seller` role atomically with profile creation. The new role appears in JWT claims at the next login.
- **D-3:** `contact_info` is a structured object with optional `email`, `phone`, and `website` fields; at least one is required.
- **D-4:** New profiles are published immediately. Moderation/approval remains out of scope (F-015/F-020 follow-ups).
- **D-5:** No additional profile fields (logo, address, categories) are required for this release.

## 14. Definition of Ready

- [x] Task-List entry with final unique ID exists (`F-003`).
- [x] This SPEC and `PLAN.md` are reviewed and approved.
- [x] Acceptance criteria are testable.
- [x] Dependencies and non-goals are explicit.
- [x] Data/API/security implications are identified.
- [x] ADR review complete; no new ADR required (see PLAN).
- [x] Test strategy defined, including PostgreSQL verification note.
