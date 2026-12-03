# SRS Analysis — Role Capabilities & Dashboard Improvements

**Source:** `docs/SRS.md` (v1.0, 2026-11-26)  
**Date:** 2026-12-03  
**Purpose:** inventory software capabilities by role, identify dashboard gaps, and define concrete dashboard improvements.

---

## 1. Shared capabilities (all authenticated users)

From §5.1 — FR-IAM-001…010:

- Unique-email registration and email ownership verification.
- Secure sign-in/sign-out and short-lived, single-use password reset.
- View/update permitted profile fields; change password after re-authentication.
- Server-side role and resource-level authorization (FR-IAM-007).
- Account deactivation/reactivation and export/deletion workflows (Should).
- Rate limiting on authentication and password-reset endpoints.

Supporting invariants: UTC persistence, exact money arithmetic (BR-009), auditability of privileged actions (BR-015).

---

## 2. Buyer capabilities (§5.2)

| ID | Capability |
|---|---|
| FR-BUY-001 | Browse published seller profiles |
| FR-BUY-002 | View active products (title, images, description, variants, price, currency, stock, seller) |
| FR-BUY-003 | Search products by keyword and compatible phone model |
| FR-BUY-004 | Filter by category, brand, price, compatible model, seller, stock status |
| FR-BUY-005 | View canonical product detail |
| FR-BUY-006 | Add in-stock variant to cart with quantity |
| FR-BUY-007 | Update quantities / remove cart items |
| FR-BUY-008 | See line totals, fees, grand total with explicit currency |
| FR-BUY-009 | Compare multiple products side by side |
| FR-BUY-010 | Comparison from canonical catalog data |
| FR-BUY-011 | Review final order summary before confirmation |
| FR-BUY-012 | Place order with idempotency key |
| FR-BUY-013 | View own order history and detail |
| FR-BUY-014 | View order status and material snapshots |
| FR-BUY-015 | Cancel order within policy (Should) |
| FR-BUY-016 | Request return within policy (Should) |
| FR-BUY-017 | Receive order lifecycle email notifications |
| FR-BUY-018 | Manage notification preferences and shipping addresses (Should) |
| FR-BUY-019 | Saved/favorite products and sellers (Could) |
| FR-BUY-020 | Verified buyer reviews after delivery (Could) |

Buyer journey (§4.1): discover → compare → cart → checkout → order → track/cancel/return.

---

## 3. Seller capabilities (§5.3)

| ID | Capability |
|---|---|
| FR-SEL-001 | Apply to become a seller |
| FR-SEL-002 | Create/edit own seller profile |
| FR-SEL-003 | Unique public profile slug |
| FR-SEL-004 | Create/edit/activate/deactivate/archive own products |
| FR-SEL-005 | Product with title, description, category, price/currency, active state |
| FR-SEL-006 | Compatible phone models and variants (color/storage) |
| FR-SEL-007 | Validated product image uploads |
| FR-SEL-008 | Set/adjust stock per variant |
| FR-SEL-009 | Low-stock threshold and alerts (Should) |
| FR-SEL-010 | Prevent invalid listings, duplicate SKUs, negative stock |
| FR-SEL-011 | Preview and publish/unpublish profile and products |
| FR-SEL-012 | View incoming orders |
| FR-SEL-013 | Order list/detail with permitted buyer information |
| FR-SEL-014 | Advance orders through valid fulfillment states |
| FR-SEL-015 | Tracking reference and carrier (Should) |
| FR-SEL-016 | Cancel/refund subject to policy and audit (Should) |
| FR-SEL-017 | **View order and inventory summaries (Must)** |
| FR-SEL-018 | Catalog import/export (Could) |
| FR-SEL-019 | Multiple warehouses (Could, later) |
| FR-SEL-020 | Promotions/discounts (Could, later) |

Seller journeys (§4.2/4.3): onboard → publish → update stock/price → receive orders → fulfill.

---

## 4. Administrator capabilities (§5.4)

| ID | Capability |
|---|---|
| FR-ADM-001 | Protected admin interface |
| FR-ADM-002 | Search/view/activate/suspend/deactivate users |
| FR-ADM-003 | Review seller applications; approve/reject/suspend/request changes |
| FR-ADM-004 | Audit actor, timestamp, action, target, reason for privileged actions |
| FR-ADM-005 | Manage roles/permissions (least privilege) |
| FR-ADM-006 | Configure platform-wide settings |
| FR-ADM-007 | Manage categories/taxonomy (Should) |
| FR-ADM-008 | Moderate reported/non-compliant listings |
| FR-ADM-009 | Controlled order interventions with reason and audit (Should) |
| FR-ADM-010 | Global defaults for cancellation/returns/notifications (Should) |
| FR-ADM-011 | **Operational metrics: registrations, seller approvals, products, orders, cancellations, notification failures (Should)** |
| FR-ADM-012 | Export filtered reports CSV (Could) |
| FR-ADM-013 | Platform announcements/support details (Should) |
| FR-ADM-014 | Prevent irreversible deletion of order/audit records |

Admin journey (§4.4): sign in → operational dashboard → search/filter → approve/moderate → configure → inspect orders/audit → export.

---

## 5. Dashboard gap analysis

| Dashboard | Currently shown | SRS capability not yet surfaced |
|---|---|---|
| Buyer | Welcome message, catalog/profile links | FR-BUY-013/014 order tracking entry, FR-BUY-006/007 cart status, FR-BUY-009 comparison, FR-BUY-019 favorites |
| Seller | Shop info, product list, edit links | FR-SEL-017 order/inventory summaries, FR-SEL-009 low-stock alert, FR-SEL-012/014 fulfillment queue |
| Admin | Users/sellers/products tables, basic stat cards | FR-ADM-011 operational metrics (registrations, orders, cancellations, notification failures), FR-ADM-003 approval queue, FR-ADM-004 audit hint |

No order/cart backend endpoints exist yet (`F-024`/`F-009` not implemented), so order-related numbers must be labeled as preview data.

---

## 6. Five dashboard improvements (selected for F-026)

1. **Buyer command center (FR-BUY-006/007/009/013/019).** Add four stat cards (active orders, cart items, comparisons, favorites) and quick-action cards linking to catalog, comparison, and order tracking. Order/cart values are preview values until their features ship.
2. **Seller operations summary (FR-SEL-009/012/014/017).** Add stat cards for total products, active listings, low-stock items, and awaiting fulfillment; add a fulfillment checklist panel with links to product management and storefront.
3. **Admin operational metrics (FR-ADM-011).** Extend the stat strip with registrations, orders, cancellations, and notification failures alongside real users/products/pending-sellers counts; mark unavailable metrics as preview.
4. **Approval & audit attention panel (FR-ADM-003/004, FR-SEL-001).** On the admin overview, surface the pending-seller count, a link to the Sellers tab, and an audit-trail note so privileged actions remain discoverable.
5. **Consistent empty/loading/preview states (SRS §8.1, NFR-ACC-001).** Use small preview badges on mock metrics and clear empty states on all dashboards, preserving the Persian RTL/Vazirmatn design and responsive breakpoints.

---

## 7. Traceability

| Improvement | SRS requirement | Component |
|---|---|---|
| 1 | FR-BUY-006, 007, 009, 013, 019 | `DashboardPage.vue` |
| 2 | FR-SEL-009, 012, 014, 017 | `SellerDashboardPage.vue` |
| 3 | FR-ADM-011 | `AdminDashboardPage.vue` |
| 4 | FR-ADM-003, 004 | `AdminDashboardPage.vue` |
| 5 | §8.1, NFR-ACC-001 | all three dashboards + `main.css` |
