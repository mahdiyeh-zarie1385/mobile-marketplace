# Software Requirements Specification (SRS)

**Product:** Mobile Phone Accessories Marketplace  
**Version:** 1.0 — Initial requirements baseline  
**Date:** 2026-11-26  
**Status:** Proposed; product decisions listed in Section 13 require confirmation.

## 1. Introduction

### 1.1 Purpose

This SRS defines the user roles, journeys, functional requirements, business rules, quality requirements, and release scope for a multi-seller mobile phone accessories marketplace. It is intended to support feature decomposition, specification/plan authoring, TDD, and phased delivery.

### 1.2 Product vision

Enable buyers to discover and compare phone accessories, build a cart, and place orders with confidence in price and stock. Enable sellers to publish trustworthy profiles and listings, manage inventory, and fulfill orders. Enable platform administrators to govern sellers, products, orders, and platform configuration.

### 1.3 Scope

The platform is a multi-seller commerce marketplace. The initial architecture is a modular monolith with a Vue 3 frontend and FastAPI backend. SQLite supports local development; PostgreSQL is the production database and authoritative concurrency-test database.

### 1.4 Terms

- **Buyer:** registered user who browses, compares, and orders products.
- **Seller:** approved user/business that owns a seller profile, listings, inventory, and incoming orders.
- **Seller profile:** public storefront with display name, slug, description, contact details, and trust information.
- **Product:** seller-owned listing for an accessory, including title, description, category, compatible phone models, images, price, and status.
- **Variant:** purchasable option of a product, such as color or compatible model, with its own price and stock.
- **Category:** marketplace taxonomy used for browsing and filtering.
- **Inventory / stock on hand:** authoritative quantity available to sell for a product variant.
- **Cart:** buyer-owned collection of intended line items; it does not reserve stock.
- **Order:** committed purchase with immutable snapshots of material terms and a defined lifecycle.
- **Active order state:** a state in which an order still commits inventory (for example pending payment or paid/processing).
- **ADR:** Architecture Decision Record.
- **SPEC/PLAN:** feature-level requirements and implementation documents.

## 2. Stakeholders and user classes

### 2.1 Buyer

Wants to find a compatible accessory, compare options and prices, understand stock and delivery expectations, complete checkout, and track an order.

### 2.2 Seller

Wants a trustworthy public storefront, straightforward listing and inventory management, clear incoming orders, and reliable fulfillment tracking.

### 2.3 Platform Administrator

Wants to operate the marketplace safely: approve sellers, moderate listings, manage users and configuration, resolve support cases, and monitor activity.

### 2.4 Public visitor

A non-authenticated visitor may browse public seller profiles and published products. Whether a visitor may add to cart or check out without an account is an open product decision.

## 3. Assumptions and constraints

1. Sellers own their profiles, listings, variants, inventory, and incoming orders.
2. A product belongs to exactly one seller; a seller may list many products.
3. Prices are stored as integer minor units plus an ISO 4217 currency code; binary floating point is never used for money.
4. Cart contents do not hold inventory. Stock is committed only when the order transaction succeeds.
5. Displayed stock and price are advisory until the order command revalidates them inside the authoritative database transaction.
6. Email is the initial notification channel.
7. The backend is authoritative for permissions, pricing snapshots, inventory, and order state.
8. PostgreSQL is mandatory in production.
9. SQLite is used for local development and tests that do not depend on PostgreSQL-specific semantics.
10. Online payments, shipping label generation, buyer reviews, and seller payouts are not assumed to be first-release requirements.

## 4. User journeys

### 4.1 Buyer journey: discover, compare, and order

1. Buyer opens the marketplace.
2. Buyer browses or searches products by keyword, category, brand, compatible phone model, price range, or seller.
3. Buyer opens a product detail page and reviews images, description, compatibility, variants, price, currency, stock status, and seller information.
4. Buyer adds one or more products to the cart, optionally from a comparison view.
5. Buyer adjusts quantities and sees line totals, estimated shipping, and the grand total.
6. Buyer signs in or registers, or continues as guest if guest checkout is enabled.
7. Buyer reviews the final order summary: products, variants, quantities, unit prices, seller, shipping destination, fees, and total.
8. Buyer confirms the order with a stable idempotency key.
9. Backend revalidates prices and stock and atomically creates the order and decrements inventory.
10. Buyer receives confirmation and can view order status and detail.
11. Buyer can cancel or request a return within the applicable policy.
12. Buyer receives order status notifications.

Alternative and exception paths:
- Stock drops before submission: show a clear conflict, refresh displayed stock, and keep the cart intact.
- Price changes before submission: show the new authoritative price and require explicit reconfirmation.
- Validation fails: preserve safe form inputs and explain field errors.
- Notification delivery fails: the committed order remains valid; notification is retried asynchronously.
- Buyer loses connection after submit: retry with the same idempotency key and return the original result.
- Insufficient stock: reject the order with a stable conflict response; never partially fulfill silently.
- Seller is suspended after listing: hide new listings and route existing orders through an administrator-approved handling policy.

### 4.2 Seller journey: onboard and publish

1. Seller registers and verifies email.
2. Seller completes a public seller profile: display name, slug, description, contact/public details, logo, and trust information.
3. Seller submits the profile for approval if platform policy requires it.
4. Seller creates categories-aware product listings: title, description, category, compatible phone models, images, variants, price/currency, and initial stock.
5. Seller previews the public storefront and product pages.
6. Seller publishes listings; only approved sellers and active products are publicly visible.
7. Seller updates stock levels and prices; existing orders keep their original snapshots.
8. Seller receives incoming order notifications and manages fulfillment.
9. Seller marks orders as processed, shipped, delivered, cancelled, or refunded according to the defined state machine.
10. Seller reviews order counts and low-stock indicators.

Alternative and exception paths:
- Profile is rejected or needs changes: show the reason and allow resubmission.
- Invalid listing data or duplicate slug/SKU: explain the conflict and prevent invalid save.
- Seller lowers stock below the quantity in an active order: reject the change or require an explicit, audited resolution.
- Seller is suspended: new listings are hidden and existing orders follow an administrator-approved handling policy.

### 4.3 Seller journey: fulfill an order

1. Seller opens the incoming orders list.
2. Seller filters by status, product, or order date.
3. Seller opens an order and sees permitted buyer shipping details and order history.
4. Seller verifies stock was committed at order creation.
5. Seller records fulfillment progress and, where enabled, a tracking reference and carrier.
6. Platform validates the state transition, records an audit entry, and notifies the buyer.
7. Seller sees the updated order status.

### 4.4 Administrator journey: operate the marketplace

1. Administrator signs in using a protected account.
2. Administrator views an operational dashboard.
3. Administrator searches and filters users, sellers, products, and orders.
4. Administrator reviews seller applications and approves, rejects, suspends, or requests changes.
5. Administrator moderates reported or non-compliant listings.
6. Administrator manages roles and permission assignments.
7. Administrator configures global settings such as platform name, support contact, enabled features, allowed currencies, and default policies.
8. Administrator manages categories and public taxonomy.
9. Administrator inspects orders for support purposes and views audit history.
10. Administrator handles abuse reports and disputes through controlled, audited actions.
11. Administrator reviews operational indicators and exports permitted reports.

Alternative and exception paths:
- Administrator attempts an action outside their permission: deny and log a security-relevant event.
- Destructive action affects orders or audit records: require confirmation and prefer archival/deactivation over deletion.
- Seller disputes a moderation decision: record the reason and review history.
- Sensitive buyer data is requested: disclose only the minimum authorized information.

## 5. Functional requirements

Priority notation: `Must` = required for first usable release; `Should` = planned shortly after; `Could` = optional/later.

### 5.1 Shared identity and account requirements

- **FR-IAM-001 (Must):** The system shall support account registration using a unique email address.
- **FR-IAM-002 (Must):** The system shall verify email ownership before enabling sensitive account operations.
- **FR-IAM-003 (Must):** The system shall support secure sign-in and sign-out.
- **FR-IAM-004 (Must):** The system shall support password reset using a short-lived, single-use token.
- **FR-IAM-005 (Must):** The system shall allow users to view and update permitted profile fields.
- **FR-IAM-006 (Must):** The system shall allow users to change passwords after re-authentication or equivalent protection.
- **FR-IAM-007 (Must):** The system shall enforce server-side role and resource-level authorization.
- **FR-IAM-008 (Should):** The system should support account deactivation and reactivation under defined policy.
- **FR-IAM-009 (Should):** The system should support account export/deletion workflows subject to legal retention requirements.
- **FR-IAM-010 (Must):** The system shall rate-limit authentication and password-reset endpoints.

### 5.2 Buyer requirements

- **FR-BUY-001 (Must):** A buyer shall be able to browse published seller profiles.
- **FR-BUY-002 (Must):** A buyer shall be able to view active products with title, images, description, variants, price, currency, stock status, and seller.
- **FR-BUY-003 (Must):** A buyer shall be able to search products by keyword and compatible phone model.
- **FR-BUY-004 (Should):** A buyer shall be able to filter products by category, brand, price range, compatible model, seller, and stock status.
- **FR-BUY-005 (Must):** A buyer shall be able to view product detail with canonical data from the catalog.
- **FR-BUY-006 (Must):** A buyer shall be able to add an in-stock product variant to a cart with a quantity.
- **FR-BUY-007 (Must):** A buyer shall be able to update quantities and remove cart items.
- **FR-BUY-008 (Must):** The system shall show line totals, fees, and the grand total using explicit currency codes.
- **FR-BUY-009 (Must):** A buyer shall be able to compare multiple products side by side on normalized attributes such as price, compatibility, seller, and stock status.
- **FR-BUY-010 (Must):** Comparison shall be derived from canonical catalog data, not stale client state.
- **FR-BUY-011 (Must):** A buyer shall be able to review a final order summary before confirmation.
- **FR-BUY-012 (Must):** A buyer shall be able to place an order with a stable idempotency key.
- **FR-BUY-013 (Must):** A buyer shall be able to view their own order history and order detail.
- **FR-BUY-014 (Must):** A buyer shall be able to view order status and material term snapshots.
- **FR-BUY-015 (Should):** A buyer shall be able to cancel an order within the applicable policy.
- **FR-BUY-016 (Should):** A buyer shall be able to request a return within the applicable policy.
- **FR-BUY-017 (Must):** The system shall send order lifecycle email notifications.
- **FR-BUY-018 (Should):** A buyer shall be able to manage notification preferences and shipping addresses.
- **FR-BUY-019 (Could):** The system could support saved/favorite products and sellers.
- **FR-BUY-020 (Could):** The system could support verified buyer reviews after delivered orders, subject to moderation.

### 5.3 Seller requirements

- **FR-SEL-001 (Must):** A user shall be able to apply to become a seller.
- **FR-SEL-002 (Must):** A seller shall be able to create and edit their own seller profile.
- **FR-SEL-003 (Must):** A seller shall be able to set a unique public profile slug.
- **FR-SEL-004 (Must):** A seller shall be able to create, edit, activate, deactivate, and archive products they own.
- **FR-SEL-005 (Must):** A product shall include a title, description, category, at least one price/currency, and an active state.
- **FR-SEL-006 (Must):** A seller shall be able to define compatible phone models and product variants such as color and storage.
- **FR-SEL-007 (Must):** A seller shall be able to upload product images subject to type, size, and content validation.
- **FR-SEL-008 (Must):** A seller shall be able to set and adjust stock quantities per variant.
- **FR-SEL-009 (Should):** A seller shall be able to configure a low-stock threshold and receive alerts.
- **FR-SEL-010 (Must):** The system shall prevent invalid listings, duplicate SKUs within a seller, and negative stock.
- **FR-SEL-011 (Must):** A seller shall be able to preview and publish/unpublish their profile and products.
- **FR-SEL-012 (Must):** A seller shall be able to view incoming orders assigned to them.
- **FR-SEL-013 (Must):** A seller shall be able to view orders in list and detail formats with permitted buyer information.
- **FR-SEL-014 (Must):** A seller shall be able to advance orders through valid fulfillment states.
- **FR-SEL-015 (Should):** A seller shall be able to record a tracking reference and carrier where enabled.
- **FR-SEL-016 (Should):** A seller shall be able to cancel or refund an order subject to policy and audit rules.
- **FR-SEL-017 (Must):** A seller shall be able to view order and inventory summaries.
- **FR-SEL-018 (Could):** A seller could import/export catalog data in a documented format.
- **FR-SEL-019 (Could):** A seller could manage multiple warehouses or stock locations in a later release.
- **FR-SEL-020 (Could):** A seller could run promotions and discounts in a later release.

### 5.4 Administrator requirements

- **FR-ADM-001 (Must):** The system shall provide a protected administrator interface.
- **FR-ADM-002 (Must):** An administrator with the required permission shall be able to search, view, activate, suspend, and deactivate user accounts.
- **FR-ADM-003 (Must):** An administrator shall be able to review seller applications and approve, reject, suspend, or request changes.
- **FR-ADM-004 (Must):** The system shall record the actor, timestamp, action, target, and reason for privileged administrative actions.
- **FR-ADM-005 (Must):** An administrator shall be able to manage roles and permission assignments according to least privilege.
- **FR-ADM-006 (Must):** An administrator shall be able to configure platform-wide settings.
- **FR-ADM-007 (Should):** An administrator shall be able to manage product categories and public taxonomy.
- **FR-ADM-008 (Must):** An administrator shall be able to moderate reported or non-compliant listings.
- **FR-ADM-009 (Should):** An administrator shall be able to perform controlled order interventions with a mandatory reason and audit record.
- **FR-ADM-010 (Should):** An administrator shall be able to configure global defaults for cancellation, returns, and notification policy.
- **FR-ADM-011 (Should):** An administrator shall be able to view operational metrics such as registrations, seller approvals, products, orders, cancellations, and notification failures.
- **FR-ADM-012 (Could):** An administrator could export filtered reports in CSV format.
- **FR-ADM-013 (Should):** An administrator shall be able to manage platform announcements and support contact details.
- **FR-ADM-014 (Must):** The system shall prevent an administrator from silently or irreversibly deleting records required for order or audit integrity.

### 5.5 Inventory, cart, and order requirements

- **FR-ORD-001 (Must):** An order shall reference one buyer, one or more order items, and their seller/product snapshots.
- **FR-ORD-002 (Must):** An order item shall capture product title, variant, SKU, unit price, currency, quantity, and seller display name at order time.
- **FR-ORD-003 (Must):** The system shall prevent stock from falling below zero and shall never oversell.
- **FR-ORD-004 (Must):** Order creation shall revalidate price, stock, seller state, and totals inside one authoritative database transaction.
- **FR-ORD-005 (Must):** Order creation shall be transactional and safe under concurrent requests for the last units of stock.
- **FR-ORD-006 (Must):** Order creation shall support an idempotency key to make client retries safe.
- **FR-ORD-007 (Must):** Order states and legal transitions shall be explicitly defined and validated server-side.
- **FR-ORD-008 (Must):** The system shall retain order transition history.
- **FR-ORD-009 (Must):** Cart contents shall not hold inventory; any short-lived stock hold must have an explicit expiry and be documented in an ADR.
- **FR-ORD-010 (Should):** The system shall support cancellation and return eligibility rules with audit records.
- **FR-ORD-011 (Must):** A product price change shall not alter the price snapshot of existing orders.
- **FR-ORD-012 (Must):** Seller deactivation or product archival shall not delete historical orders.
- **FR-ORD-013 (Must):** All monetary amounts in an order shall share one currency, or the order shall be rejected.
- **FR-ORD-014 (Must):** Insufficient stock shall produce a stable conflict response and no partial order.
- **FR-ORD-015 (Must):** Comparison and cart displays shall be derived from canonical catalog data and revalidated at checkout.

### 5.6 Notifications and integration requirements

- **FR-NTF-001 (Must):** The system shall send email verification and password-reset messages.
- **FR-NTF-002 (Must):** The system shall send order created/paid/processing/shipped/delivered/cancelled/refunded messages as applicable.
- **FR-NTF-003 (Should):** The system should send low-stock alerts to sellers.
- **FR-NTF-004 (Must):** Notification delivery failure shall not roll back a committed order.
- **FR-NTF-005 (Must):** Notification work shall be retryable and deduplicated.
- **FR-INT-001 (Could):** The system could accept payment gateway webhooks using signature verification and idempotent processing.
- **FR-INT-002 (Could):** The system could integrate with shipping carriers through an adapter.
- **FR-INT-003 (Could):** The system could integrate with SMS vendors through an adapter.

## 6. Business rules

- **BR-001:** A seller can manage only their own profile, products, variants, inventory, and incoming orders.
- **BR-002:** A buyer can access only their own cart and private order data.
- **BR-003:** Public visitors can access only published seller profiles and active products.
- **BR-004:** Displayed stock and price are advisory; the order transaction is authoritative.
- **BR-005:** Cart items do not hold inventory.
- **BR-006:** Stock on hand must never be negative; a decrement that would make it negative must fail the whole order transaction.
- **BR-007:** Duplicate order requests with the same idempotency key return the original result and do not double-decrement stock.
- **BR-008:** Active order states commit inventory; terminal states do not.
- **BR-009:** Money is stored as integer minor units plus a currency code, never binary floating point.
- **BR-010:** An order preserves a snapshot of product title, variant, SKU, unit price/currency, seller name, fees, and applicable policy version.
- **BR-011:** A price, stock, or seller-status change never rewrites an existing order snapshot.
- **BR-012:** A seller may not reduce stock below quantities committed by active orders without an explicit, audited resolution.
- **BR-013:** External notification, shipping, and payment calls do not occur inside the order database transaction.
- **BR-014:** Product comparison uses canonical catalog values, not cached or client-supplied values.
- **BR-015:** Administrative actions affecting accounts, sellers, products, orders, or platform policy are audited.

## 7. Data requirements

Core entities are described in `docs/ARCHITECTURE.md`. At minimum:
- User, Role, Permission, SellerProfile
- Category, Product, ProductImage, ProductVariant
- InventoryItem (stock on hand, low-stock threshold)
- Cart, CartItem
- Order, OrderItem, OrderEvent
- Notification / OutboxMessage, AuditLog
- Payment (only when payment functionality is approved)
- Shipment (only when shipping integration is approved)

Data requirements:
- Enforce referential integrity.
- Use unique constraints for email, seller slug, seller-scoped SKU, idempotency scope/key, and other natural uniqueness rules.
- Use check constraints for non-negative stock, positive prices and quantities, and valid order states.
- Index common lookups: seller + product status, category + active state, compatible model, order + buyer + created date, order + seller + status, variant + stock.
- Define retention and deletion rules before production.
- Do not cascade-delete orders or audit records when a user, seller, product, or variant is deactivated.

## 8. External interface requirements

### 8.1 User interface

Responsive web UI for desktop, tablet, and mobile. Required user-facing states include loading, empty, validation, conflict, success, and recoverable error. Comparison, cart, and checkout must present currency codes and stock status clearly.

### 8.2 API

REST API under `/api/v1`, documented by OpenAPI. Requests and responses use explicit schemas. Timestamps use UTC ISO 8601. Monetary amounts are decimal strings with an explicit currency code; they are never transmitted as JSON numbers.

### 8.3 Email

Email adapter must support templated, localized messages and delivery status tracking. Vendor selection is deferred to deployment requirements.

### 8.4 Payment and shipping interfaces

Optional integrations must be defined in feature-specific specifications and ADRs before implementation. Internal order state is authoritative; external status is reconciled through verified, idempotent webhooks.

## 9. Non-functional requirements

- **NFR-SEC-001:** All protected operations shall enforce backend authorization and ownership checks.
- **NFR-SEC-002:** Passwords shall be stored using a modern adaptive password hash such as Argon2id.
- **NFR-SEC-003:** Authentication, password reset, public search/product endpoints, cart operations, and checkout endpoints shall be rate-limited.
- **NFR-SEC-004:** Secrets and sensitive personal data shall not be written to logs.
- **NFR-SEC-005:** State-changing cookie-authenticated requests shall be protected against CSRF.
- **NFR-SEC-006:** Product image uploads shall be validated by type, size, and content and stored outside the web root.
- **NFR-REL-001:** A committed order shall remain committed even if email delivery fails.
- **NFR-REL-002:** Order creation shall be safe under concurrent attempts and client retries.
- **NFR-PERF-001:** Initial target: p95 under 500 ms for ordinary API calls under an agreed test load, excluding external integrations.
- **NFR-PERF-002:** Product search and order creation shall be benchmarked with representative catalog sizes and peak cart activity.
- **NFR-SCALE-001:** The modular monolith shall support horizontal application scaling without relying on in-process session state.
- **NFR-MAINT-001:** Code changes shall include automated tests and relevant documentation.
- **NFR-MAINT-002:** Database changes shall be managed through Alembic migrations.
- **NFR-OBS-001:** The system shall provide structured logs, request IDs, health checks, and metrics for critical operations.
- **NFR-BCP-001:** Production shall have documented backups and tested restore procedures.
- **NFR-ACC-001:** The UI shall target WCAG 2.2 AA.
- **NFR-PRIV-001:** The platform shall minimize personal data and define retention/export/deletion procedures.

Targets are provisional until load, uptime, and recovery requirements are agreed.

## 10. Acceptance criteria for first usable release

1. A buyer can find an active seller and product, compare products, add items to a cart, and place an order.
2. A buyer can view their own order and cannot access another buyer's order or cart.
3. A seller can manage their profile, products, variants, images, prices, inventory, and incoming orders.
4. The system prevents overselling when multiple buyers concurrently purchase the last units of a variant.
5. Order retries with the same idempotency key do not create duplicate orders or double-decrement stock.
6. A product price or stock change after ordering does not alter an existing order's snapshots.
7. An administrator can approve/suspend sellers, moderate listings, and manage core platform settings with audited actions.
8. Cart quantities exceeding stock are rejected at checkout with a stable conflict response.
9. Order notifications are queued reliably; notification failure does not invalidate the order.
10. Backend tests pass on SQLite where portable and PostgreSQL for production-specific behavior, including concurrency.
11. Frontend tests and critical Playwright journeys (browse → compare → cart → order and listing → inventory → fulfillment) pass.
12. Migrations can upgrade a clean PostgreSQL database and the previous supported schema.

## 11. Out of scope for the first usable release unless explicitly approved

- Multi-warehouse or multi-location stock models.
- Dropshipping, consignment, and seller payouts.
- Group buying, auctions, and bidding.
- Native mobile applications.
- Video content and live selling.
- Advanced CRM/marketing automation.
- AI recommendations or conversational shopping.
- Multi-region active-active deployment.
- Event sourcing and microservices.
- Advanced analytics warehouse.

## 12. Traceability to feature backlog

| Requirement area | Backlog task |
|---|---|
| Foundation and tooling | F-001 |
| Identity and accounts | F-002 |
| Roles and permissions | F-003 |
| Seller onboarding/profile | F-004 |
| Product catalog and pricing | F-005 |
| Inventory and stock levels | F-006 |
| Public discovery and detail | F-007 |
| Product comparison | F-008 |
| Shopping cart | F-009 |
| Orders and concurrency | F-010 |
| Buyer order management | F-011 |
| Seller fulfillment | F-012 |
| Cancellation, returns, refunds | F-013 |
| Notifications | F-014 |
| Administration and audit | F-015 |
| Payments | F-016 |
| Shipping integrations | F-017 |
| Reporting | F-018 |
| Production readiness | F-019 |

## 13. Product decisions requiring confirmation

These decisions must be resolved before the affected feature is marked Ready:

1. Is guest checkout allowed, or must every buyer create an account?
2. Is seller onboarding automatically published or administrator-approved?
3. Are prices displayed and charged in one currency or multiple currencies? Which currencies are supported at launch?
4. Is online payment mandatory at checkout, optional, or out of scope for the first release? If required, which gateway, refund rules, and payment timing apply?
5. Which countries, languages, and phone-model compatibility data are in the initial launch?
6. Is shipping handled by flat rates, carrier integration, or seller-defined rules?
7. What are the cancellation and return windows, and who pays return shipping?
8. Is stock held briefly during checkout, and if so for how long? Any hold mechanism requires an ADR.
9. Are product images served from local storage or a managed image/CDN service?
10. Are seller subscriptions, listing fees, or platform commissions part of the business model?
11. Are buyer reviews and seller ratings required for the first release?
12. What are the expected user count, order volume, peak checkout concurrency, uptime target, RPO, and RTO?
