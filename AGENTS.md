# AGENTS.md — Engineering Rules for AI Agents

## 1. Mission and product context

You are contributing to a production-minded **mobile phone accessories marketplace**. The system has three primary user roles:

1. **Buyer (customer)** — discovers products, compares accessories, manages a cart, places orders, and tracks fulfillment.
2. **Seller** — manages a public seller profile, product listings, prices, inventory, and incoming orders.
3. **Platform Administrator** — manages platform-wide configuration, users, seller approvals, policies (shipping, returns, disputes), support operations, and auditability.

Core capabilities include seller profiles, product listings, product comparison, a shopping cart, and order management. The product is a commerce platform, not merely a product-grid UI. Correctness of inventory, pricing, order state transitions, authorization, privacy, and auditability are critical.

Your job is to make the smallest correct, maintainable, secure change that satisfies an approved specification. Do not silently expand scope.

## 2. Source-of-truth hierarchy

When instructions conflict, use this order:

1. Explicit user instruction for the current task.
2. Approved feature `SPEC.md`.
3. Approved feature `PLAN.md`.
4. Accepted ADRs in `docs/adr/`.
5. `docs/SRS.md` and `docs/ARCHITECTURE.md`.
6. Existing implementation and tests.
7. Your assumptions.

Never treat an assumption as an approved requirement. Record unresolved product or technical questions in the feature spec and ask for clarification when the answer changes data integrity, security, user-visible behavior, or scope.

## 3. Mandatory feature intake gate

Before implementing any new feature or material behavior change:

1. Read this file and the relevant architecture, SRS, ADRs, and existing code.
2. Add the feature to `Task-List.md` with a unique ID, owner/status, dependencies, priority, and links to its documents.
3. Create a feature folder: `docs/features/<FEATURE-ID>-<short-name>/`.
4. Create both `SPEC.md` and `PLAN.md` in that folder.
5. In `SPEC.md`, define problem, actors, scope, non-goals, user journey, requirements, business rules, API/UI behavior, data impact, security/privacy, edge cases, and measurable acceptance criteria.
6. In `PLAN.md`, list ordered implementation steps, tests to write first, migration/rollback approach, documentation changes, and completion checks.
7. Identify architectural decisions. If a decision changes system boundaries, data model strategy, consistency, security, deployment, integrations, or a long-lived dependency, create an ADR under `docs/adr/`. If no ADR is needed, state why in the plan.
8. Obtain human approval of the specification and plan when the work changes product behavior, data contracts, security, or architecture.
9. Only then begin implementation.

Do not create empty placeholder specs merely to bypass this gate. A small bug fix may use a lightweight issue entry, but any behavior change or feature still requires an explicit test and documented expected behavior.

## 4. Required development method: TDD

Use Red → Green → Refactor for every behavior change:

1. **Red:** Write a focused test that expresses the required behavior and fails for the expected reason.
2. **Green:** Implement the minimum code needed to pass the test.
3. **Refactor:** Improve structure without changing behavior; keep the tests green.
4. Add regression tests for discovered defects.
5. Run the relevant test suite after each meaningful change.

Do not write implementation first and retroactively add superficial tests. Tests must assert observable behavior, not private implementation details.

### Test layers

- Unit tests: pure business rules, validation, pricing and promotion calculation, inventory rules, comparison logic, cart totals, order state transitions.
- Integration tests: database repositories, transactions, API endpoints, migrations, payment/shipping adapter contracts.
- Contract tests: API schemas and integration payloads, including payment webhook payloads.
- End-to-end tests: critical journeys such as browse → compare → cart → checkout → order, and seller listing → inventory update → order fulfillment.
- Security tests: authorization boundaries, object-level access (buyers cannot read others' orders; sellers cannot edit others' listings), input validation, rate limits, and session/token behavior.
- Concurrency tests: simultaneous attempts to buy the last units of stock, and concurrent cart-to-order conversions. These must run against PostgreSQL.

**Mandatory rule:** All new User Journeys must have corresponding End-to-End tests written using Playwright. A journey is not complete until its `frontend/e2e/*.spec.ts` test exists and covers the documented primary path.

SQLite is useful for fast local tests, but it is not a substitute for PostgreSQL integration tests. Do not claim production-grade inventory or order concurrency based only on SQLite test results.

## 5. Architecture principles

- Start with a **modular monolith** and explicit domain boundaries (catalog, sellers, inventory, cart, orders, payments, identity, administration).
- Keep business rules out of FastAPI route handlers and Vue components.
- Separate API, application/use-case, domain, and infrastructure concerns.
- Depend on interfaces/ports in application logic; isolate database, email, payment gateway, shipping carrier, and image storage behind adapters.
- Use dependency injection at module boundaries.
- Prefer boring, proven technology over novelty.
- Avoid premature microservices, event sourcing, CQRS, distributed locks, and unnecessary abstractions.
- Make important side effects explicit and observable.
- Use UTC for persisted timestamps.
- Treat money as a first-class value: store amounts in minor units or `Decimal` with an explicit currency code; never use binary floating point for prices or totals.

## 6. Backend rules

- Use Python type hints throughout production code.
- Use FastAPI routers only for HTTP concerns: parsing, authentication context, response mapping, and status codes.
- Put use cases in application services and invariants in domain logic.
- Use Pydantic request/response schemas; never expose ORM objects directly.
- Use SQLAlchemy 2.x typed mappings and explicit transaction boundaries.
- Use Alembic for every schema change. Never rely on `create_all()` in production.
- Keep database sessions request-scoped and close them reliably.
- Do not perform network calls while holding a database transaction or row lock.
- Use stable error codes and a consistent error response envelope.
- Validate ownership and authorization server-side on every protected operation.
- Use pagination for potentially unbounded collections such as product listings, seller catalogs, and order history.
- Use idempotency keys for order creation, payment confirmation, and other retry-sensitive commands.
- Do not log passwords, access tokens, payment details, private notes, or unnecessary personal data.

## 7. Inventory, pricing, and order correctness rules

Commerce correctness is a critical invariant:

- A product must never oversell. Available stock must never go below zero, and stock must be decremented atomically inside the authoritative database transaction.
- Prices and stock shown to a buyer are advisory. The order command must revalidate price, stock, and seller state inside the authoritative database transaction before the order is accepted.
- Cart contents do not hold inventory. Stock is committed only when the order is placed. Any short-lived stock hold must have an explicit expiry and be documented in an ADR.
- An order must retain a snapshot of material terms at order time (product title, SKU, unit price and currency, seller display name, shipping fee, and applicable promotion/policy version) so later listing edits do not rewrite history.
- Order state transitions (for example, pending → paid → fulfilled, with cancellation and refund paths) must be explicit, validated server-side, and recorded with an audit entry.
- Payment status is authoritative only when verified from the payment gateway, never from a client-side success callback.
- Use database-level protection where possible. PostgreSQL is authoritative for oversell prevention; evaluate a conditional update with row locking (for example, `UPDATE ... WHERE stock >= quantity`) plus a non-negative stock constraint, or an equivalent transactional strategy. Document the chosen implementation in an ADR.
- Handle duplicate client retries with idempotency keys.
- Never rely on frontend stock or price checks to prevent overselling or stale pricing.
- Product comparison must be derived from canonical catalog data, not from stale client state.

## 8. Frontend rules

- Use Vue 3 Composition API with TypeScript and `<script setup>`.
- Keep pages, reusable components, composables, API clients, stores, and domain-specific view models separate.
- Use Pinia for shared client state such as the cart and comparison selection only where needed; do not mirror all server state globally.
- Use a typed API client generated from or checked against the OpenAPI schema.
- Centralize authentication handling, error mapping, and request correlation.
- Validate forms for usability (for example, quantity and stock limits), but treat backend validation as authoritative.
- Provide loading, empty, success, error, and retry states for listings, search, comparison, cart, and checkout.
- Ensure keyboard navigation, semantic HTML, visible focus, labels, and accessible error messages.
- Do not put authorization decisions only in the UI.
- Avoid giant components and duplicated business logic.

## 9. API and compatibility

- Prefix public APIs with `/api/v1`.
- Use explicit request and response schemas.
- Use consistent naming, status codes, pagination, filtering, and error structures.
- Do not make breaking API changes without a documented migration/deprecation plan.
- Keep OpenAPI accurate and review generated schema changes.
- Use UTC ISO 8601 timestamps in API payloads.
- Express monetary amounts as decimal strings with an explicit currency code; never transmit money as a JSON number.

## 10. Security and privacy baseline

- Apply least privilege and deny by default.
- Enforce role permissions and resource ownership in backend use cases: buyers may only read their own orders and carts; sellers may only modify their own profile, listings, inventory, and incoming orders.
- Hash passwords using a modern password-hashing algorithm such as Argon2id via a maintained library.
- Use secure, HttpOnly, SameSite cookies for browser sessions where feasible; if using bearer tokens, define refresh, revocation, storage, and CSRF/XSS mitigations in an ADR.
- Protect state-changing cookie-authenticated requests against CSRF.
- Rate-limit login, password reset, public search and product endpoints, cart operations, and checkout endpoints.
- Verify email addresses before enabling sensitive account actions, including seller onboarding.
- Use short-lived, single-use password-reset tokens.
- Validate product image uploads by type, size, and content; store outside the web root and serve through a controlled path.
- Keep secrets out of source control and frontend bundles, including payment gateway credentials.
- Maintain audit records for privileged actions, seller approvals, price and inventory changes, and important order state transitions.
- Define retention, export, and deletion processes for personal data.
- Do not claim legal compliance (GDPR or otherwise) without a documented legal and operational review.

## 11. Database and migrations

- SQLite is the default local development database and may be used for fast unit/integration tests that do not depend on PostgreSQL-specific behavior.
- PostgreSQL is the production database and the authoritative database for concurrency, locking, constraints, JSON behavior, and production migration validation.
- Use SQLAlchemy 2.x and Alembic.
- Keep migrations deterministic, reviewed, and reversible where practical.
- Test migrations from the previous released schema against PostgreSQL.
- Avoid SQLite-specific SQL in application logic.
- Use portable types and constraints where possible; isolate PostgreSQL-specific features behind migrations/repositories and document them.
- Never use SQLite in production.

## 12. External integrations and side effects

- Email, SMS, payment gateway, shipping carrier, and image storage must be behind adapter interfaces.
- Use an outbox pattern for reliable delivery of order notifications, fulfillment events, and other side effects when required.
- Do not send an email or call a payment/shipping API before the database transaction commits.
- Make webhook handlers authenticated, idempotent, and replay-safe.
- Store external payment and shipment IDs with their synchronization status.
- Retry transient failures with bounded exponential backoff; route exhausted failures to a reviewable failure state.
- Never assume payment success from a client callback; rely on a verified gateway webhook or an authoritative gateway query.

## 13. Observability and operations

- Use structured logs with request/correlation IDs.
- Expose health and readiness endpoints without leaking internals.
- Record metrics for API latency, error rates, oversell conflicts, failed payments, order state transition failures, queue lag, notification failures, and integration failures.
- Use traces where the deployment complexity justifies them.
- Provide database backups, restore tests, migration procedures, and an incident runbook before production launch.
- Define retention and redaction for logs.
- Do not add monitoring infrastructure without a concrete operational requirement.

## 14. Code quality

- Follow the repository's formatter, linter, and type-checker configuration.
- Prefer clear names and small functions with one responsibility.
- Avoid broad exception catches; translate known exceptions at boundaries.
- Never suppress a failing test or weaken an assertion just to obtain a green build.
- Do not add dependencies without explaining why, checking maintenance/security posture, and updating the relevant ADR when material.
- Remove dead code and unused dependencies introduced by your change.
- Do not add TODO comments as a substitute for completing required work. If deferred, create a tracked task.

## 15. Required workflow for every task

Before editing:
- Inspect repository structure, relevant modules, tests, and docs.
- Read linked SPEC, PLAN, and ADRs.
- Confirm the task is approved and not blocked.
- State assumptions and likely files to change in your work plan.

During work:
- Follow TDD.
- Keep changes scoped.
- Update tests, API schemas, migrations, docs, and examples together.
- Never fabricate command output or claim tests ran if they did not.

Before completion:
- Run formatter and linter.
- Run type checks.
- Run focused tests, then the relevant full suite.
- Run PostgreSQL integration/concurrency tests when the feature touches persistence or inventory/order correctness.
- Review migration upgrade and rollback behavior.
- Check authorization and privacy implications.
- Update `Task-List.md`, feature `PLAN.md`, and relevant docs.
- Report exactly what changed, commands actually run, results, known limitations, and follow-up tasks.

## 16. Definition of Ready (DoR)

A feature is Ready only when:
- It has a Task-List entry and unique ID.
- `SPEC.md` and `PLAN.md` exist and are reviewed.
- User journey and acceptance criteria are testable.
- Dependencies and non-goals are explicit.
- Data/API/security implications are identified.
- Required ADRs exist or the plan records why none is required.
- Test strategy is defined, including PostgreSQL tests when relevant.

## 17. Definition of Done (DoD)

A feature is Done only when:
- All acceptance criteria pass.
- TDD evidence exists in the test suite.
- Relevant unit, integration, and E2E tests pass.
- PostgreSQL-specific tests pass where applicable.
- Authorization, validation, error, and edge cases are covered.
- Migrations and rollback notes are complete.
- API documentation and user-facing behavior are updated.
- Logs/metrics are adequate for operations.
- No known critical security or data-integrity defect remains.
- `Task-List.md` and `PLAN.md` are updated.
- The agent provides an honest completion report.

## 18. Agent communication protocol

For each task, report:
1. Task ID and linked specification.
2. Understanding of expected behavior.
3. Assumptions and unresolved questions.
4. Planned files/modules and tests.
5. Implementation summary.
6. Tests and commands actually executed with results.
7. Migration/operational impact.
8. Remaining risks or follow-up tasks.

If asked to implement a feature without its SPEC/PLAN, stop at the intake gate and create or request approval for those documents. Do not bypass this rule because the requested change appears small.
