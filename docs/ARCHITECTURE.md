# Software Architecture Document (SAD)

**Product:** Mobile Phone Accessories Marketplace  
**Status:** Initial architecture baseline  
**Version:** 1.0  
**Date:** 2026-11-26

## 1. Purpose and scope

This document describes the logical and deployment architecture for a multi-seller mobile phone accessories marketplace. It establishes the technical baseline, key quality attributes, domain boundaries, persistence strategy, inventory and money model, order consistency model, and evolution rules.

The first release targets a single deployable product serving many sellers and buyers. The architecture deliberately starts as a modular monolith. Microservices are not a first-release requirement.

## 2. Architecture drivers

1. Never oversell a product variant, including under concurrent checkout.
2. Keep displayed price, money arithmetic, and order snapshots correct across currencies.
3. Support three roles: buyer, seller, platform administrator.
4. Enable iterative delivery with TDD and documented feature specifications.
5. Keep local development easy with SQLite while using PostgreSQL as the production source of truth.
6. Maintain clear seams for future payments, shipping, messaging, and scaling.
7. Protect personal data and enforce server-side authorization.

## 3. Technology baseline

| Concern | Choice | Notes |
|---|---|---|
| Frontend | Vue 3 + TypeScript + Vite | Composition API, Vue Router, Pinia where appropriate |
| Backend | FastAPI + Python | Versioned REST API |
| Validation | Pydantic | Request/response contracts |
| ORM | SQLAlchemy 2.x | Typed mappings and explicit transactions |
| Migrations | Alembic | All schema changes versioned |
| Local DB | SQLite | Development and fast tests only |
| Production DB | PostgreSQL | Authoritative transactional database |
| Backend tests | pytest | Unit, integration, contract, concurrency |
| Frontend tests | Vitest + Vue Test Utils | Component and composable tests |
| E2E | Playwright | Critical user journeys |
| API contract | OpenAPI | FastAPI-generated, reviewed |
| CI | Repository CI system | Lint, type-check, tests, migration checks |
| Background work | Start with a database-backed/outbox worker or a small task worker | Select concrete technology in an ADR when required |
| Cache/broker | Not required initially | Add only for measured need |

Suggested frontend libraries (subject to ADR or dependency review): Vue Router, Pinia, a maintained form/validation library, and a maintained money-formatting library. Do not hand-roll currency arithmetic.

## 4. Architectural style

### 4.1 Modular monolith

One backend application and one primary relational database, internally divided into domain modules. This provides straightforward transactions and deployment while preserving boundaries for future extraction.

### 4.2 Backend layers

- **API layer:** FastAPI routers, authentication dependencies, request parsing, response serialization.
- **Application layer:** use cases, orchestration, transaction boundaries, authorization checks.
- **Domain layer:** entities, value objects, policies, inventory, money, and order invariants.
- **Infrastructure layer:** SQLAlchemy repositories, email/payment/shipping adapters, worker, external clients, image storage.

Domain modules must not import FastAPI or vendor-specific infrastructure. Infrastructure implements interfaces required by application/domain layers.

### 4.3 Suggested repository structure

```text
/
├── AGENTS.md
├── Task-List.md
├── README.md
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── router/
│   │   ├── modules/
│   │   ├── components/
│   │   ├── composables/
│   │   ├── services/api/
│   │   └── stores/
│   └── tests/
├── backend/
│   ├── app/
│   │   ├── api/v1/
│   │   ├── core/
│   │   ├── modules/
│   │   │   ├── identity/
│   │   │   ├── sellers/
│   │   │   ├── catalog/
│   │   │   ├── inventory/
│   │   │   ├── comparison/
│   │   │   ├── cart/
│   │   │   ├── orders/
│   │   │   ├── notifications/
│   │   │   ├── administration/
│   │   │   ├── payments/       # introduced with payment phase
│   │   │   └── shipping/       # introduced with shipping phase
│   │   ├── infrastructure/
│   │   └── main.py
│   ├── migrations/
│   └── tests/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── SRS.md
│   ├── ROADMAP.md
│   ├── adr/
│   ├── features/
│   └── templates/
├── infra/
└── .github/workflows/
```

## 5. Context and main components

```text
 Buyer Browser        Seller Browser        Admin Browser
       |                     |                     |
       +---------------------+---------------------+
                             |
                         Vue 3 SPA
                             |
                        HTTPS / REST
                             |
                           FastAPI
                             |
       +---------------------+----------------------+
       |                     |                      |
  Identity/RBAC        Commerce Modules        Administration
       |           +-----+-----+-----+-----+           |
       |           |     |     |     |     |           |
   User/Profile Sellers CatalogInventory Cart Orders Audit/Config
                             |
                  SQLAlchemy / Unit of Work
                             |
                    PostgreSQL (production)
                    SQLite (local development)
                             |
                Outbox / Background Worker
                    |          |          |
                  Email    Payments*   Shipping*
```

`*` Optional later-phase integrations.

## 6. Domain model overview

Core entities and relationships (final schema is refined in feature specifications and ADRs):

- **User:** identity, email, password hash, status, locale, timestamps.
- **Role / Permission:** authorization capabilities. A user may hold more than one role where product policy allows.
- **SellerProfile:** public storefront, slug, description, verification/approval state, contact details, logo.
- **Category:** taxonomy for browsing and filtering; compatible phone models are a related lookup.
- **Product:** seller-owned listing, title, description, category, images, status, timestamps.
- **ProductVariant:** purchasable option (color, compatible model, storage), SKU, price amount, currency, active state.
- **InventoryItem:** stock on hand and low-stock threshold for a variant.
- **Cart:** buyer-owned collection of intended items; does not hold stock.
- **CartItem:** variant reference, quantity, and displayed price snapshot for UI only.
- **Order:** buyer, seller, status, totals, idempotency key, material term snapshots, timestamps.
- **OrderItem:** product/variant snapshot, quantity, unit price amount, currency, line total.
- **OrderEvent:** append-only record of important state transitions.
- **Notification / OutboxMessage:** queued side effects and delivery state.
- **AuditLog:** actor, action, target, timestamp, request correlation, redacted metadata.
- **Payment:** optional later-phase payment intent/transaction/refund references; never store raw card data.
- **Shipment:** optional later-phase carrier, tracking reference, and status.

Use explicit foreign keys, unique constraints, check constraints, indexes, and deletion policies. Prefer deactivation/soft deletion for records referenced by orders.

## 7. Identity and authorization

Use role-based access control plus resource ownership checks.

- Buyer: manage own profile, cart, and orders; read public seller and product data.
- Seller: manage only own seller profile, products, variants, inventory, and incoming orders.
- Administrator: access platform administration according to explicit permission scopes.
- Public visitor: read only published seller profiles and active products.

A role is not sufficient by itself. For example, product endpoints must verify that the requested product belongs to the authenticated seller. Administrative actions must be audited.

Authentication strategy (cookie session versus bearer/refresh token) must be selected in an ADR before implementation. For browser-first deployment, secure HttpOnly cookies are a strong default; include CSRF protection and SameSite policy. Never store long-lived credentials in localStorage.

## 8. Money and inventory model

### 8.1 Money model

- Store monetary amounts as integer minor units plus an ISO 4217 currency code (see ADR-0004).
- Never use binary floating point for price, totals, discounts, fees, or refunds.
- Use `Decimal` only at parsing/formatting boundaries and for external integration, converting back to minor units explicitly.
- An order must use one currency across all items and fees, or be rejected.
- Order items snapshot unit price and currency; later catalog edits never rewrite history.
- API payloads express money as decimal strings with an explicit currency code.

### 8.2 Inventory model

- Stock on hand is authoritative per `ProductVariant`.
- A `CHECK` constraint prevents negative stock.
- Displayed stock is a read model and is advisory until order commit.
- Cart items never hold stock. Any short-lived stock hold must have an explicit expiry and an ADR.
- Seller stock edits must not invalidate quantities already committed by active orders.
- Low-stock thresholds are advisory notifications, not part of the oversell invariant.

## 9. Order transaction and oversell prevention

The order use case must re-check all relevant conditions inside one database transaction. The final concurrency mechanism is recorded in ADR-0003 and must be finalized before F-010 implementation.

Recommended PostgreSQL approach:

- Decrement stock with a conditional update such as `UPDATE inventory SET stock_on_hand = stock_on_hand - :qty WHERE variant_id = :id AND stock_on_hand >= :qty`, asserting one affected row.
- Use row locking (`SELECT ... FOR UPDATE`) or an equivalent proven strategy when multiple lines or variants are involved; lock in a deterministic order to avoid deadlocks.
- Revalidate price, seller status, quantities, and currency inside the same transaction.
- Add an idempotency key unique per buyer/request scope so retries return the original order and do not double-decrement stock.
- Return a clear conflict response (HTTP 409) when stock or price no longer permits the order.
- Commit the order, order events, and outbox notification records atomically.
- Dispatch email/payment/shipping work only after commit.

SQLite does not provide equivalent PostgreSQL row-locking semantics. Keep fast tests on SQLite where portable, but run the concurrency suite against PostgreSQL in CI and before release.

## 10. Order lifecycle

Initial suggested states:

- `PENDING_PAYMENT` — payment phase only; inventory committed or held per approved policy.
- `PAID` — payment confirmed, ready for processing.
- `PROCESSING` — seller preparing the order.
- `SHIPPED` — handed to carrier, tracking recorded where supported.
- `DELIVERED` — fulfilment complete.
- `CANCELLED_BY_BUYER`
- `CANCELLED_BY_SELLER`
- `RETURN_REQUESTED`
- `RETURNED`
- `REFUNDED`
- `EXPIRED` — unpaid order expired under configured policy.

State transitions must be explicit and validated by a domain policy. Not every transition is legal. Store transition history in `OrderEvent`; do not silently overwrite important lifecycle events. Cancellation and return paths must define how committed stock is restored, with audit records.

## 11. Database strategy

### 11.1 SQLite

- Default local development configuration.
- Useful for fast tests of portable business logic and basic persistence.
- Enable foreign-key enforcement for every connection.
- Use migrations in development just as in production.
- Do not rely on SQLite behavior for production concurrency, locking, JSON operators, or PostgreSQL-specific constraints.
- SQLite in-memory tests can behave differently depending on connection pooling; configure the test engine/pool intentionally.

### 11.2 PostgreSQL

- Required for production.
- Required for authoritative inventory/order concurrency tests.
- Required for migration validation.
- Use connection pooling appropriate to the deployment.
- Define backup, restore, retention, and upgrade procedures before production.

### 11.3 ORM and migrations

SQLAlchemy 2.x is the persistence abstraction. Alembic manages schema evolution. Keep domain logic independent of SQLAlchemy where practical. Never modify a released migration; add a new migration. Review generated migrations manually.

## 12. API design

- Base path: `/api/v1`.
- REST conventions and resource-oriented endpoints.
- OpenAPI is the API contract.
- Use Pydantic schemas for input/output.
- Standard error structure with stable machine-readable code, human-readable message, and optional field errors.
- Pagination for list endpoints, including search, catalog, seller products, and order history.
- Use idempotency keys on order creation and payment-related commands.
- Use ETags/version fields or explicit conflict handling for concurrent edits to inventory and products.
- Use UTC ISO 8601 timestamps and decimal-string money with explicit currency codes.

Indicative endpoint groups:

- `/auth/*`, `/users/me`
- `/sellers`, `/sellers/me`, `/sellers/{slug}`
- `/products`, `/sellers/{seller_id}/products`
- `/products/search`, `/products/compare`
- `/categories`
- `/cart`, `/cart/items`
- `/orders`, `/orders/{order_id}`
- `/sellers/me/orders`
- `/admin/users`, `/admin/sellers`, `/admin/products`, `/admin/settings`, `/admin/audit-logs`

Exact endpoint contracts belong in feature SPECs.

## 13. Frontend architecture

Vue 3 + TypeScript SPA. Organize by business module rather than only by technical file type. Use typed API clients. Keep server state distinct from ephemeral UI state: Pinia is appropriate for the cart and comparison selection, while catalog and order data are fetched and cached conservatively. Use route guards for user experience but always enforce authorization on the backend.

Required UX states: loading, empty, validation error, conflict (price/stock changed), server error, success, and retry. Accessibility target should be WCAG 2.2 AA as a product goal, validated progressively.

## 14. Notifications and background work

Start with email notifications for account verification, order placement/status changes, cancellation/refund, and low-stock alerts. SMS/push are later options.

Use an outbox pattern when a committed order must reliably trigger a notification. A worker claims pending outbox messages, sends through an adapter, and records attempts/results. Retries must be bounded and observable. Never send an email or call an external API before the order transaction commits.

## 15. Payments and shipping integrations

These are optional capabilities and should not block the first order release unless business requirements demand them.

Payments:
- Use a payment gateway adapter and hosted/tokenized payment UI.
- Never store card numbers or CVV.
- Treat signed webhooks as authoritative for asynchronous payment status.
- Make webhook processing authenticated, idempotent, and replay-safe.
- Define refund and cancellation policy before enabling payment.

Shipping:
- Use a carrier adapter for rates, labels, and tracking where enabled.
- Store external shipment IDs and status.
- Never assume carrier status is authoritative for internal order state; reconcile explicitly.

## 16. Security, privacy, and compliance

Threat model at minimum: account takeover, privilege escalation, insecure direct object references, order enumeration, brute force, CSRF/XSS, injection, malicious image uploads, webhook spoofing/replay, secret leakage, and personal-data overexposure.

Controls:
- Secure password hashing, email verification, password reset, rate limiting.
- Server-side RBAC and ownership checks.
- Secure cookies/CSRF controls or a documented token architecture.
- TLS in transit and encrypted backups/storage where available.
- Secrets management, including payment gateway credentials.
- Validated image uploads stored outside the web root.
- Audit logs for privileged and sensitive operations.
- Data minimization, retention/deletion workflows, and export capability.
- Privacy notice and terms reviewed before launch.
- A formal legal review is required before making compliance claims.

## 17. Non-functional targets

Initial targets to validate and adjust with actual usage:

- Uptime: design for 99.5% monthly uptime in the first production stage; raise only when justified.
- Performance: p95 API latency under 500 ms for ordinary read/write endpoints, excluding external integrations; catalog search and checkout should be measured separately.
- Correctness: zero oversold units under concurrent checkout.
- Security: no known critical/high vulnerabilities at release.
- Recovery: define explicit RPO/RTO before production; initial proposal RPO ≤ 24 hours and RTO ≤ 8 hours, then tighten based on business need.
- Accessibility: target WCAG 2.2 AA.
- Maintainability: automated tests, migrations, linting, type checks, and documented operations.

These are proposed engineering targets, not measured guarantees.

## 18. Deployment view

Initial deployment may consist of:
- Static frontend hosting or a web server/CDN.
- FastAPI application behind a reverse proxy/load balancer.
- PostgreSQL.
- A background worker for outbox and notifications.
- SMTP/email vendor.
- Centralized logs and basic metrics.
- Backup storage separate from the primary database.
- Object storage or controlled static storage for product images.

Containerize components for repeatable development and deployment. Use environment-specific configuration and secrets. Do not commit production credentials. Build CI stages for lint/type-check/test/build/migration validation. Production deployment should use a reviewed migration-before/after strategy with rollback planning.

## 19. Architecture risks

| Risk | Impact | Mitigation |
|---|---|---|
| Overselling under concurrency | Critical | PostgreSQL conditional update/row locking, idempotency, concurrency tests |
| Money rounding or currency mismatch | High | Integer minor units, explicit currency, order snapshots, boundary tests |
| SQLite/PostgreSQL behavior mismatch | High | PostgreSQL CI integration suite |
| Unauthorized access to another seller's data | Critical | Object-level authorization tests |
| Stale price/stock between cart and order | High | Transactional revalidation before commit |
| Notification failure after order | Medium | Transactional outbox, retry and monitoring |
| Malicious image upload | High | Type/size/content validation, storage outside web root |
| Scope expansion | High | Feature intake gate, phased roadmap, non-goals |

## 20. ADR governance

Create one ADR for each material architecture decision. ADRs are immutable historical records: supersede rather than rewrite accepted decisions. At minimum, create ADRs for:

- Modular monolith and module boundaries (ADR-0001).
- SQLite/PostgreSQL strategy (ADR-0002).
- Inventory oversell prevention and transaction model (ADR-0003).
- Money representation and currency model (ADR-0004).
- Authentication/session strategy.
- Outbox/background worker strategy.
- Payment, shipping, and image-storage choices when those phases begin.

## 21. Open decisions

The following product decisions must be resolved in relevant feature SPECs before implementation:

- Which product categories and compatible phone models are supported at launch?
- Is seller onboarding self-service, administrator-approved, or both?
- Are guest carts/checkout supported, or are buyer accounts mandatory?
- Is payment required at checkout, optional, or out of scope for the first release?
- Which currencies and locales are supported initially?
- Is shipping a flat rate, seller-defined, or carrier-integrated?
- What are the cancellation, return, and refund policies?
- Is stock held briefly during checkout, and if so for how long?
- Which email/SMS vendors and image storage are required?
- Are seller subscriptions, listing fees, or commissions part of the business model?
