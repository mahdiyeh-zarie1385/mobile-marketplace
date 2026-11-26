# Implementation Plan — F-002 Authentication (Login & Register)

- Status: Done (2026-11-26)
- Related SPEC: `SPEC.md`
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0005-authentication-strategy.md`

## 1. Implementation approach

Build the minimal identity module inside the modular monolith: domain value objects and use cases, application ports for password hashing/token issuance, and infrastructure adapters for SQLAlchemy, Argon2id, and JWT. FastAPI routers handle only HTTP parsing, auth context, and response mapping. Vue 3 pages consume a typed API client; auth state is held in memory.

Bootstrap just enough backend/frontend tooling to run tests (approved as D-2). No business logic is placed in routers or components.

## 2. Ordered tasks (TDD: Red → Green → Refactor)

### Step 0 — Bootstrap (approved)
- Files: `backend/pyproject.toml`, `backend/app/main.py`, `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`.
- Test first: a smoke API test asserting `GET /health` returns 200; a frontend smoke test mounting the app shell.
- Green: minimal FastAPI app and Vue/Vite shell.
- Refactor: tidy config, no behavior change.

### Step 1 — Password hashing port and Argon2id adapter
- Files: `backend/app/modules/identity/ports/password_hasher.py`, `backend/app/modules/identity/infrastructure/argon2_password_hasher.py`, `backend/tests/unit/test_password_hasher.py`.
- Red tests: hash differs from plaintext; verify correct password; reject wrong password; hash is not plaintext; two hashes of same password differ.
- Green: implement with `argon2-cffi`.
- Refactor: extract parameter constants.

### Step 2 — Token service port and JWT adapter
- Files: `backend/app/modules/identity/ports/token_service.py`, `backend/app/modules/identity/infrastructure/jwt_token_service.py`, `backend/tests/unit/test_token_service.py`.
- Red tests: encode returns signed token; decode returns claims; expired token rejected; wrong issuer/audience rejected; tampered signature rejected; `jti` present.
- Green: implement with PyJWT, config-driven secret, `iss`/`aud`, 15-minute expiry.
- Refactor: centralize claim constants.

### Step 3 — User repository and migration
- Files: `backend/app/modules/identity/domain/user.py`, `backend/app/modules/identity/infrastructure/sqlalchemy_user_repository.py`, `backend/app/infrastructure/database.py`, `backend/migrations/versions/0001_create_users.py`, `backend/tests/integration/test_user_repository.py`.
- Red tests: save and find by normalized email; duplicate email raises conflict; hash never exposed in repository reads.
- Green: SQLAlchemy 2.x model, Alembic migration, repository with unique constraint.
- Refactor: typed mappings, transaction boundaries.

### Step 4 — Register use case
- Files: `backend/app/modules/identity/application/register_user.py`, `backend/tests/unit/test_register_user.py`.
- Red tests: creates user with hashed password; duplicate email maps to conflict; email normalized; validation errors surfaced; no partial persist.
- Green: implement use case with fake repository/hasher in tests.
- Refactor: move validation to domain value objects.

### Step 5 — Login use case
- Files: `backend/app/modules/identity/application/login_user.py`, `backend/tests/unit/test_login_user.py`.
- Red tests: correct credentials issue token; wrong password/unknown email give identical generic failure; disabled user denied; token claims derived from stored roles.
- Green: implement use case.
- Refactor: unify failure path to avoid enumeration.

### Step 6 — API layer
- Files: `backend/app/api/v1/auth.py`, `backend/app/api/v1/users.py`, `backend/app/api/v1/schemas.py`, `backend/app/core/error_handling.py`, `backend/app/core/config.py`, `backend/tests/integration/test_auth_api.py`, `backend/tests/contract/test_openapi.py`.
- Red tests: register 201/409/422, login 200/401, `/users/me` 200/401, error envelope, OpenAPI contains auth paths.
- Green: routers, Pydantic schemas, dependency injection, stable error codes, basic rate limiting.
- Refactor: thin routers; ensure no business rules in handlers.

### Step 7 — Vue frontend
- Files: `frontend/src/modules/auth/pages/LoginPage.vue`, `frontend/src/modules/auth/pages/RegisterPage.vue`, `frontend/src/modules/auth/api.ts`, `frontend/src/services/api/client.ts`, `frontend/src/stores/auth.ts`, `frontend/src/router/index.ts`, `frontend/tests/auth/login.spec.ts`, `frontend/tests/auth/register.spec.ts`.
- Red tests: validation state, success/error mapping, token stored in memory, protected route fallback.
- Green: implement with `<script setup>` + TypeScript, typed client, Pinia only for in-memory auth state.
- Refactor: shared form state and error mapping, no duplicated business logic.

### Step 8 — Documentation and backlog
- Update `docs/features/F-002-auth/PLAN.md`, `Task-List.md`, and ADR status at completion.

## 3. Database and migration plan

- Alembic revision creates `users` with UUID primary key, unique normalized email, password hash, status, roles, `email_verified`, timestamps.
- Add index on `email` (unique) and `status`.
- Rollback: `downgrade` drops only the `users` table; no other tables exist yet.
- Validate upgrade on a clean PostgreSQL database; SQLite used for fast tests where portable.
- Never modify a released migration; future changes add new revisions.

## 4. API and frontend plan

- Endpoints: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/users/me`.
- Pydantic request/response schemas with explicit status codes and stable error codes.
- Frontend routes `/login`, `/register`, and a protected route using the token in memory.
- Provide loading, empty (not applicable), validation, server error, success, and retry states.

## 5. Test plan

- Unit: hasher, JWT, register use case, login use case.
- Integration: repository on SQLite and PostgreSQL; auth API via `TestClient`.
- Contract: OpenAPI schema contains auth paths and schemas.
- Security: enumeration resistance, no secret leakage, invalid token variants, disabled user, rate-limit boundary.
- E2E: Playwright register/login journeys (after frontend is available).
- Concurrency: none in this feature.

## 6. Observability and operations

- Structured logs with request/correlation IDs; never log passwords, tokens, or hashes.
- Metrics: registration count, login success/failure count, rate-limit hits, token validation failures.
- Health endpoint for readiness.
- Runbook note: how to rotate the JWT signing secret and invalidate all tokens.

## 7. Risks and mitigations

- Missing foundation tooling slows TDD — bootstrap minimally with approval.
- Enumeration via timing/message differences — identical error responses on login failures.
- Token in memory lost on refresh — acceptable for first release; refresh strategy in ADR-0005.
- In-process rate limiting not horizontally scalable — documented as production-hardening follow-up.

## 8. Rollout and rollback

- Feature-flagged by route registration; no data migrations affecting existing production data.
- Rollback: remove auth routes and frontend pages; drop the `users` table via a new migration if deployed.

## 9. Completion checklist

- [x] SPEC/PLAN/ADR approved before implementation.
- [x] Acceptance criteria pass (except PostgreSQL-specific verification — see limitation below).
- [x] Red tests demonstrated before Green implementation for hasher, JWT, register, login, API, and Vue pages.
- [x] Unit and integration tests pass (45 backend tests).
- [ ] PostgreSQL integration test for unique email passes — **not executed: no PostgreSQL instance or `psql` is available in this environment.** Must be run before production release.
- [x] Type checks pass (`vue-tsc --noEmit` and `vite build`). No backend linter/mypy is configured yet (F-001 follow-up).
- [x] Alembic migration reviewed; upgrade → downgrade → upgrade verified against SQLite.
- [x] Security/privacy review complete: no password/hash/token logging, generic auth failures, stable error codes, rate limiting, in-memory token storage.
- [x] Frontend tests pass (10 Vitest tests).
- [x] `Task-List.md` and PLAN updated.

## 10. Known limitations and follow-ups

- PostgreSQL was not available in this environment (`psql` absent, no `DATABASE_URL`). The unique-email constraint and migration must be re-verified against PostgreSQL before release, per ADR-0002.
- Rate limiting uses a bounded in-memory limiter; replace with a shared store before horizontal scaling (tracked in production hardening).
- Email verification, password reset, refresh-token rotation, and revocation lists are deferred identity work; the JWT claim model already includes `jti`.
- Backend formatting/lint/type tooling is not configured yet; F-001 must add it.
- E2E Playwright journeys for register/login were not added in this increment; component-level Vitest coverage is in place.
