# Delivery Roadmap

This roadmap proposes an incremental path from an empty repository to a production-ready first release of the mobile phone accessories marketplace. It is a sequencing recommendation, not authorization to skip feature SPEC/PLAN approval.

## Phase 0 — Engineering foundation

**Tasks:** F-001  
**Outcome:** reproducible development environment and quality gates.

- Repository layout, Vue 3 frontend and FastAPI backend bootstraps.
- Formatting, linting, type checking, test runners.
- CI pipeline.
- Environment configuration and secret handling.
- SQLite local configuration and PostgreSQL instance for integration tests.
- Alembic baseline and health endpoints.
- Initial ADRs (modular monolith, database environments, money model).

**Exit gate:** clean clone can run frontend/backend and all baseline checks in documented steps.

## Phase 1 — Identity and access control

**Tasks:** F-002, F-003  
**Outcome:** secure accounts and role boundaries.

- Registration, email verification, login/logout, password reset.
- User profile basics.
- Roles and permission model.
- Object-level authorization tests for buyers, sellers, and administrators.

**Exit gate:** role and ownership tests prove buyers cannot access other buyers' carts/orders and sellers cannot edit other sellers' listings.

## Phase 2 — Seller profiles and product catalog

**Tasks:** F-004, F-005  
**Outcome:** sellers can publish products.

- Seller application/profile and public slug.
- Administrator approval workflow if required.
- Categories, compatible models, variants, prices/currency, images, and active state.
- Public seller storefront and product detail pages.

**Exit gate:** only eligible sellers and active products are public; money-rounding and image-upload tests pass.

## Phase 3 — Inventory and discovery

**Tasks:** F-006, F-007  
**Outcome:** trustworthy stock display and product discovery.

- Stock on hand per variant and low-stock indicators.
- Non-negative stock constraints and seller edit rules.
- Search, filters (category, brand, model, price, seller), and pagination.
- Canonical product data used by all read models.

**Exit gate:** inventory constraints and search/contract tests pass; displayed stock matches canonical inventory.

## Phase 4 — Comparison and cart

**Tasks:** F-008, F-009  
**Outcome:** buyers can evaluate and collect products.

- Side-by-side product comparison from canonical catalog data.
- Cart add/update/remove, line totals, fees, and grand totals.
- Currency consistency and advisory stock warnings.
- Responsive, accessible UI states.

**Exit gate:** comparison and cart E2E journeys pass; cart never holds inventory.

## Phase 5 — Order core

**Tasks:** F-010  
**Outcome:** safe transactional order placement.

- Order state machine and legal transitions.
- Idempotency keys for order creation.
- Transactional price/stock revalidation.
- PostgreSQL oversell prevention mechanism (ADR-0003).
- Material term snapshots and immutable order history.
- Concurrency integration tests against PostgreSQL.

**Exit gate:** simultaneous conflicting requests cannot oversell a variant; retries do not duplicate orders or double-decrement stock.

## Phase 6 — Buyer, seller, and returns workflows

**Tasks:** F-011, F-012, F-013  
**Outcome:** usable end-to-end commerce product.

- Buyer order history and detail.
- Seller incoming orders and fulfillment progression.
- Cancellation, returns, and refund eligibility rules.
- Stable conflict and error responses.

**Exit gate:** buyer and seller Playwright journeys pass; order transition history is complete.

## Phase 7 — Notifications and administration

**Tasks:** F-014, F-015  
**Outcome:** operational platform controls and communication.

- Email verification and order lifecycle email.
- Outbox/worker and low-stock alerts.
- Administrator seller approval, listing moderation, settings, and audit log.
- Basic operational metrics.

**Exit gate:** notification failures are retryable and do not corrupt orders; privileged actions are audited.

## Phase 8 — Optional business integrations

**Tasks:** F-016, F-017, F-018  
**Outcome:** payments, shipping, and reporting if approved.

Each integration requires a dedicated SPEC, PLAN, threat review, adapter contract, and ADR. Do not couple core order correctness to an external vendor's uptime. Signed webhooks must be idempotent and replay-safe.

## Phase 9 — Production readiness

**Tasks:** F-019  
**Outcome:** deployable and supportable application.

- Security review and dependency scanning.
- Load/performance testing for catalog search and checkout.
- PostgreSQL migration validation.
- Backup and restore exercise.
- Monitoring, alerting, incident and rollback runbooks.
- Privacy, terms, retention, and operational review.

**Release gate:** all P0 tasks Done, no unresolved critical security/data-integrity issues, restore test successful, and product decisions resolved.
