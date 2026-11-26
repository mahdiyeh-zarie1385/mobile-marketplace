# Task List

This file is the project-wide intake and delivery control for the mobile phone accessories marketplace. Every feature must be registered here before implementation. A task is not Ready until its `SPEC.md` and `PLAN.md` exist and are reviewed.

## Status definitions

- `Proposed` — captured, not yet specified.
- `Specifying` — SPEC/PLAN are being prepared.
- `Review` — awaiting product/architecture approval.
- `Ready` — approved and eligible for implementation.
- `In Progress` — implementation underway using TDD.
- `Blocked` — waiting on a dependency or decision.
- `In Review` — implementation complete, awaiting review/verification.
- `Done` — Definition of Done satisfied.
- `Deferred` — intentionally postponed with rationale.

## Priority definitions

- `P0` — release blocker, security, or core data integrity (including oversell prevention).
- `P1` — required for first usable release.
- `P2` — valuable, can follow initial release.
- `P3` — optional enhancement.

## Feature intake checklist

For every new feature:
- [ ] Assign a unique ID (`F-###`).
- [ ] Add the task below with priority, dependencies, status, and links.
- [ ] Create `docs/features/F-###-short-name/SPEC.md`.
- [ ] Create `docs/features/F-###-short-name/PLAN.md`.
- [ ] Define buyer/seller/admin journeys as applicable.
- [ ] Add testable acceptance criteria and edge cases, including inventory and order invariants.
- [ ] Identify data, API, authorization, privacy, and operational impact.
- [ ] Create required ADR(s), or document why no ADR is needed.
- [ ] Review and approve before implementation.
- [ ] Implement Red → Green → Refactor.
- [ ] Run PostgreSQL concurrency tests where inventory or orders are involved.
- [ ] Update this list and the feature PLAN at completion.

## Initial project backlog

| ID | Feature / Workstream | Priority | Status | Dependencies | Specification | Plan |
|---|---|---:|---|---|---|---|
| F-001 | Repository foundation, tooling, CI, configuration | P0 | Proposed | — | `docs/features/F-001-foundation/SPEC.md` | `docs/features/F-001-foundation/PLAN.md` |
| F-002 | Identity: registration, login, JWT access token, `/users/me` | P0 | Done | F-001 (minimal bootstrap covered here) | `docs/features/F-002-auth/SPEC.md` | `docs/features/F-002-auth/PLAN.md` |
| F-003 | Seller profile & public storefront (name, bio, shop_name, contact_info) | P1 | Done | F-002 | `docs/features/F-003-seller-profile/SPEC.md` | `docs/features/F-003-seller-profile/PLAN.md` |
| F-004 | Product management CRUD (title, description, price, stock, category, images) | P0 | Done | F-003 | `docs/features/F-004-product-management/SPEC.md` | `docs/features/F-004-product-management/PLAN.md` |
| F-005 | Public product catalog, search, filters, pagination | P1 | Done | F-003, F-004 | `docs/features/F-005-product-catalog/SPEC.md` | `docs/features/F-005-product-catalog/PLAN.md` |
| F-006 | Inventory management, stock levels, low-stock alerts | P0 | Proposed | F-003, F-004 | `docs/features/F-006-inventory/SPEC.md` | `docs/features/F-006-inventory/PLAN.md` |
| F-007 | (Deferred) Public discovery/detail — superseded by F-005 | P1 | Deferred | F-005 | — | — |
| F-008 | Product comparison | P1 | Proposed | F-004, F-005 | `docs/features/F-008-comparison/SPEC.md` | `docs/features/F-008-comparison/PLAN.md` |
| F-009 | Shopping cart, quantities, totals | P0 | Proposed | F-004, F-005, F-006 | `docs/features/F-009-cart/SPEC.md` | `docs/features/F-009-cart/PLAN.md` |
| F-010 | Order lifecycle, transactional stock validation, idempotency | P0 | Proposed | F-002, F-004, F-006, F-009 | `docs/features/F-010-orders/SPEC.md` | `docs/features/F-010-orders/PLAN.md` |
| F-011 | Buyer order history and order detail | P1 | Proposed | F-010 | `docs/features/F-011-buyer-orders/SPEC.md` | `docs/features/F-011-buyer-orders/PLAN.md` |
| F-012 | Seller order management and fulfillment | P1 | Proposed | F-003, F-010 | `docs/features/F-012-seller-orders/SPEC.md` | `docs/features/F-012-seller-orders/PLAN.md` |
| F-013 | Cancellation, returns, and refunds policy | P1 | Proposed | F-010, F-011, F-012 | `docs/features/F-013-returns/SPEC.md` | `docs/features/F-013-returns/PLAN.md` |
| F-014 | Email notifications and order status messages | P1 | Proposed | F-010 | `docs/features/F-014-notifications/SPEC.md` | `docs/features/F-014-notifications/PLAN.md` |
| F-015 | Platform administration, moderation, configuration, audit | P1 | Proposed | F-002, F-020 | `docs/features/F-015-admin/SPEC.md` | `docs/features/F-015-admin/PLAN.md` |
| F-016 | Payment collection, refunds, payment webhooks | P2 | Proposed | F-010, F-014 | `docs/features/F-016-payments/SPEC.md` | `docs/features/F-016-payments/PLAN.md` |
| F-017 | Shipping and fulfillment integrations | P2 | Proposed | F-010, F-012 | `docs/features/F-017-shipping/SPEC.md` | `docs/features/F-017-shipping/PLAN.md` |
| F-018 | Reporting, operational dashboards, exports | P2 | Proposed | F-010, F-015 | `docs/features/F-018-reporting/SPEC.md` | `docs/features/F-018-reporting/PLAN.md` |
| F-019 | Production hardening, backup/restore, observability, security review | P0 | Proposed | F-001–F-015, F-020 | `docs/features/F-019-production-readiness/SPEC.md` | `docs/features/F-019-production-readiness/PLAN.md` |
| F-020 | Role-based access control and seller/admin authorization | P0 | Proposed | F-002, F-003 | `docs/features/F-020-rbac/SPEC.md` | `docs/features/F-020-rbac/PLAN.md` |

## Current sprint

No sprint has been committed yet. Select work only from tasks whose status is `Ready`.

## Change log

| Date | Change |
|---|---|
| 2026-11-16 | Initial backlog and feature-intake workflow created for the earlier platform concept. |
| 2026-11-26 | Re-baselined backlog for the mobile phone accessories marketplace: seller profiles, products, comparison, cart, and orders. |
| 2026-11-26 | F-002 completed with TDD: registration, login, JWT access tokens, `/users/me`, Vue Login/Register pages, Alembic migration. Minimal repo bootstrap was included per approved D-2; F-001 full CI/tooling remains open. Email verification, password reset, and refresh tokens are deferred follow-ups. |
| 2026-11-26 | Seller Profile & Storefront intake approved as F-003: self-service seller role on profile creation, structured contact_info, immediate publishing. Former RBAC scope moved to F-020; duplicate F-004 deferred. |
| 2026-11-26 | F-003 completed with TDD: seller profile API/domain, atomic seller-role grant, Alembic revision 0002, Vue edit and public storefront pages. Cross-user updates via `/sellers/me` return 404 to avoid existence disclosure. PostgreSQL verification still pending (no local instance). |
| 2026-11-27 | Product Management intake approved as F-004: decimal-string price + currency stored as minor units, product-level stock, soft archive, validated image URLs. Overlapping F-005 deferred; downstream dependencies updated. |
| 2026-11-27 | F-004 completed with TDD: catalog domain/use cases, seller-scoped product API, Alembic revision 0003, Vue list/add/edit/delete-confirmation pages. Archived products return 404; writes require a seller profile. PostgreSQL verification still pending (no local instance). |
| 2026-11-27 | Product Catalog/Search/Filter intake approved as F-005: public `/catalog/products` endpoints, currency-scoped price filters, active products from published sellers, literal escaped case-insensitive search. F-007 deferred; downstream dependencies repointed. |
| 2026-11-27 | F-005 completed with TDD: public catalog query/repository/API (search, category, price+currency, pagination), Vue catalog grid and detail pages. No schema change. PostgreSQL verification still pending (no local instance). |
