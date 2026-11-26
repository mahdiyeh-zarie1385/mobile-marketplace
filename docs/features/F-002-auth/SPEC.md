# Feature Specification — F-002 Authentication (Login & Register)

- Status: Approved
- Owner: AI agent / product owner
- Related backlog item: `F-002` (Identity, registration, login, sessions)
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0005-authentication-strategy.md`

## 1. Problem and objective

The marketplace has no way to identify buyers, sellers, or administrators. Users need to create an account and sign in so that ownership checks (buyer orders/cart, seller listings/orders) and privileged actions can be enforced on the backend. This feature establishes the minimal, secure identity foundation: registration, login, password hashing, and a short-lived JWT access token that later features can authenticate against.

## 2. Actors and permissions

- **Public visitor:** may register and log in; may not access protected endpoints.
- **Registered user (buyer):** may log in and access their own profile endpoint.
- **Seller / Administrator:** later features extend this principal with roles; this feature only issues tokens carrying the user's current roles.
- **Forbidden:** unauthenticated access to protected endpoints; any user reading another user's account data; any client choosing its own roles or claims.

## 3. User journeys

### Primary: register
1. Visitor opens the registration page and enters email, password, and confirmation.
2. Frontend validates field presence, email shape, and password rules for usability.
3. Visitor submits; backend validates authoritatively.
4. Backend creates the user with an Argon2id password hash and an unverified-email status.
5. Backend returns a stable success response; frontend shows a success state and redirects to login.

### Primary: login
1. Visitor/registered user opens the login page and enters email and password.
2. Backend verifies credentials with constant-time-equivalent behavior: the same generic error is returned for unknown email and wrong password.
3. On success, backend issues a short-lived JWT access token and returns it with non-sensitive user metadata.
4. Frontend stores the token only in memory and attaches it to subsequent API requests.
5. Frontend exposes a protected route that uses `/api/v1/users/me` to confirm the token.

### Alternative and failure paths
- Duplicate email: HTTP 409 with a stable error code; no user created.
- Validation failure: HTTP 422 with field errors; safe inputs preserved in the form.
- Unknown email or wrong password: HTTP 401 with one generic message; no user enumeration.
- Expired/malformed/signature-invalid token: HTTP 401; frontend clears UI auth state and offers retry.
- Network failure during submit: frontend shows retry state; registration is idempotent by email uniqueness, login is safe to retry.
- Rate limit exceeded: HTTP 429 with a stable error code and retry guidance.

## 4. Scope

### In scope
- User persistence model with unique email, Argon2id password hash, status, roles, and timestamps.
- Alembic migration creating the users table.
- Registration endpoint, login endpoint, and a protected `/users/me` endpoint.
- JWT access token creation and validation (HS256, short expiry, issuer/audience, subject, roles, `jti`).
- Backend password hashing behind a port/adapter.
- Minimal request/response schemas and a stable error envelope.
- Vue 3 Login and Register pages with typed API client calls, loading/validation/success/error/retry states.
- pytest tests written before implementation (Red → Green → Refactor).

### Out of scope
- Email verification delivery, password reset, refresh-token rotation, and revocation lists (follow-up identity work; the strategy is defined in ADR-0005).
- Seller profile, product, inventory, cart, comparison, and order features.
- Social login, multi-factor authentication, and account deletion/export.
- Production-grade rate-limit storage and distributed revocation (deferred to production hardening with an ADR).
- Full Vue design system; only the pages and API client needed for this feature.

## 5. Functional requirements

- **FR-AUTH-001 (Must):** The system shall create a user from a unique email address and a password meeting the documented rules.
- **FR-AUTH-002 (Must):** The system shall store passwords using Argon2id and never store or log plaintext passwords.
- **FR-AUTH-003 (Must):** The system shall reject duplicate registration with HTTP 409 and a stable error code.
- **FR-AUTH-004 (Must):** The system shall authenticate a user by email and password.
- **FR-AUTH-005 (Must):** The system shall return the same generic 401 response for unknown email and wrong password.
- **FR-AUTH-006 (Must):** The system shall issue a signed JWT access token on successful login with `sub`, `roles`, `iat`, `exp`, `jti`, `iss`, and `aud` claims.
- **FR-AUTH-007 (Must):** The system shall reject expired, malformed, or invalidly signed tokens with HTTP 401.
- **FR-AUTH-008 (Must):** The system shall expose `/api/v1/users/me` that returns only the authenticated user's non-sensitive data.
- **FR-AUTH-009 (Must):** The system shall enforce authorization in the backend, never in the Vue UI alone.
- **FR-AUTH-010 (Must):** The system shall rate-limit login and registration endpoints.
- **FR-AUTH-011 (Must):** New users shall have `email_verified = false`; this fact shall be exposed in the token and `/users/me` response for later gating.
- **FR-AUTH-012 (Should):** Frontend shall validate inputs for usability while treating backend validation as authoritative.
- **FR-AUTH-013 (Should):** Frontend shall keep the access token in memory only, not in localStorage.

## 6. Business rules and invariants

- **BR-AUTH-001:** Email is stored normalized (trimmed and lowercased) and is unique case-insensitively.
- **BR-AUTH-002:** Password must be 8–128 characters and must not be whitespace-only; no extra complexity rule applies at launch (D-3).
- **BR-AUTH-003:** A password hash is never returned by any API, log, or error path.
- **BR-AUTH-004:** Token expiry is 15 minutes; a longer-lived token requires an ADR update.
- **BR-AUTH-005:** Token claims are derived server-side from persisted user state; client-supplied claims are ignored.
- **BR-AUTH-006:** Disabled users cannot log in even with a previously valid token (status check on `/users/me` and at login).
- **BR-AUTH-007:** Registration creates the user in a single transaction; a partial user is never persisted.
- **BR-AUTH-008:** All money, inventory, and order rules are untouched by this feature.

## 7. UX/API behavior

### Pages
- `/register`: email, password, confirm password; field errors, submit/loading state, success state, generic server error, retry, link to login.
- `/login`: email, password; generic auth error, validation errors, loading state, success redirect, link to register.
- Protected example route rendering `/users/me` data with an unauthorized fallback.

### API endpoints (under `/api/v1`)
- `POST /auth/register` → `201` with `{ id, email, roles, email_verified, created_at }`.
- `POST /auth/login` → `200` with `{ access_token, token_type: "bearer", expires_in, user: {...} }`.
- `GET /users/me` → `200` with the authenticated user's non-sensitive data; `401` without a valid token.

### Error envelope
```json
{ "error": { "code": "AUTH_INVALID_CREDENTIALS", "message": "Invalid email or password.", "field_errors": [] } }
```
Stable codes: `AUTH_EMAIL_ALREADY_EXISTS`, `AUTH_INVALID_CREDENTIALS`, `AUTH_INVALID_TOKEN`, `AUTH_RATE_LIMITED`, `VALIDATION_ERROR`.

## 8. Data impact

- New `users` table: `id` (UUID), `email` (unique, normalized), `password_hash`, `status`, `roles` (JSON array of validated enum values), `email_verified` (boolean), `created_at`, `updated_at`.
- New `token_revocations` table is **not** in this feature; see ADR-0005 for the future design.
- Alembic migration is required; `create_all()` is forbidden in production.
- Existing orders/snapshots are unaffected. No backfill exists because the repository has no schema yet.
- Deletion/retention: user deletion is out of scope; deactivation uses `status`.

## 9. Security and privacy

- Argon2id via a maintained library; parameters documented and configurable.
- No plaintext password, token, or hash in logs or error responses.
- Constant behavior for unknown email vs wrong password to prevent enumeration.
- Rate limits on register and login.
- JWT signed with HS256; secret from environment/config, never committed; `iss`/`aud` validated; `jti` present for future revocation.
- HttpOnly/Secure/SameSite cookie strategy and XSS/CSRF mitigations are defined in ADR-0005; this feature keeps the access token in frontend memory and does not use cookie-authenticated state-changing requests.
- Object-level access: `/users/me` derives identity from the token, never from a request parameter.

## 10. Edge cases

- Email with surrounding whitespace or mixed case on registration/login.
- Concurrent registrations with the same email: unique constraint plus conflict mapping.
- Password at length boundaries (8 and 128), Unicode passwords, whitespace-only password.
- Empty/malformed `Authorization` header, expired token, token signed with wrong secret, token with wrong audience/issuer.
- Disabled user with a valid token.
- Duplicate submission from UI; rate-limit boundary.
- Clock skew minimal; expiry validation uses UTC.
- Database unavailable during login/register: mapped to a 5xx error envelope without leaking internals.

## 11. Acceptance criteria

1. **Given** a new email, **when** a registration request is submitted, **then** a user is created with an Argon2id hash and the response contains no password field.
2. **Given** an existing email, **when** registration is repeated, **then** HTTP 409 with `AUTH_EMAIL_ALREADY_EXISTS` is returned and no duplicate row exists.
3. **Given** a registered user, **when** correct credentials are submitted, **then** a signed JWT is returned with the required claims and a 15-minute expiry.
4. **Given** a wrong password or unknown email, **when** login is submitted, **then** an identical HTTP 401 `AUTH_INVALID_CREDENTIALS` response is returned.
5. **Given** an expired or tampered token, **when** `/users/me` is called, **then** HTTP 401 `AUTH_INVALID_TOKEN` is returned.
6. **Given** a valid token, **when** `/users/me` is called, **then** only that user's non-sensitive data is returned.
7. **Given** a disabled user, **when** login is attempted, **then** authentication is denied.
8. **Given** repeated login attempts beyond the configured limit, **when** another attempt is made, **then** HTTP 429 is returned.
9. **Given** a user registers on the Vue page, **when** the request succeeds, **then** a success state is shown and the user can navigate to login.
10. **Given** a user logs in on the Vue page, **when** the request succeeds, **then** the token is held in memory and a protected route can load `/users/me` data.
11. TDD evidence: tests for register, login, and JWT were written and observed failing before implementation, then passing after.
12. PostgreSQL integration tests for the unique-email constraint pass, and the Alembic migration upgrades a clean database.

## 12. Test strategy

- **Unit (Red first):** password hashing/verification, token encode/decode and claim validation, register/login use cases with in-memory fake repository.
- **Integration:** SQLAlchemy user repository against SQLite and PostgreSQL; unique-email conflict; Alembic migration.
- **Contract/API:** FastAPI `TestClient` tests for register, login, `/users/me`, error envelope, and OpenAPI schema.
- **Security:** enumeration resistance, no password/hash leakage, invalid token variants, disabled user, rate limit.
- **E2E (frontend):** Playwright register and login journeys with mocked/real API as appropriate.
- **Concurrency:** not required for this feature; inventory/order concurrency belongs to F-010.

## 13. Dependencies and resolved decisions

- **D-1:** Feature ID is `F-002`; the existing backlog numbering is retained. Document paths use `docs/features/F-002-auth/`.
- **D-2:** Minimal backend/frontend bootstrapping is approved as Step 0 of the PLAN.
- **D-3:** Password rule is length 8–128 only; no extra complexity requirement at launch.
- **D-4:** Registration is open to everyone.
- **D-5:** Email verification delivery, password reset, and refresh-token rotation are deferred follow-ups and are not required for this feature to be Done.
- **D-6:** Secrets are supplied by environment variables (`JWT_SECRET`, database URL); local/dev/test values are documented and never committed.

## 14. Definition of Ready

- [x] Task-List entry with unique ID exists (`F-002`).
- [x] This SPEC and `PLAN.md` are reviewed and approved.
- [x] Acceptance criteria are testable.
- [x] Dependencies and non-goals are explicit.
- [x] Data/API/security implications are identified.
- [x] ADR-0005 (authentication strategy) is reviewed.
- [x] Test strategy defined; PostgreSQL tests identified for unique-email constraint.
