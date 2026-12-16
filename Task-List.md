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
| F-010 | Admin panel (users, sellers, products, seller approval) | P1 | Done | F-002, F-003, F-004 | `docs/features/F-010-admin-panel/SPEC.md` | `docs/features/F-010-admin-panel/PLAN.md` |
| F-011 | Buyer order history and order detail | P1 | Proposed | F-024 | `docs/features/F-011-buyer-orders/SPEC.md` | `docs/features/F-011-buyer-orders/PLAN.md` |
| F-012 | Seller order management and fulfillment | P1 | Proposed | F-003, F-024 | `docs/features/F-012-seller-orders/SPEC.md` | `docs/features/F-012-seller-orders/PLAN.md` |
| F-013 | Cancellation, returns, and refunds policy | P1 | Proposed | F-024, F-011, F-012 | `docs/features/F-013-returns/SPEC.md` | `docs/features/F-013-returns/PLAN.md` |
| F-014 | Email notifications and order status messages | P1 | Proposed | F-024 | `docs/features/F-014-notifications/SPEC.md` | `docs/features/F-014-notifications/PLAN.md` |
| F-015 | Platform administration, moderation, configuration, audit | P1 | Proposed | F-002, F-020 | `docs/features/F-015-admin/SPEC.md` | `docs/features/F-015-admin/PLAN.md` |
| F-016 | Payment collection, refunds, payment webhooks | P2 | Proposed | F-024, F-014 | `docs/features/F-016-payments/SPEC.md` | `docs/features/F-016-payments/PLAN.md` |
| F-017 | Shipping and fulfillment integrations | P2 | Proposed | F-024, F-012 | `docs/features/F-017-shipping/SPEC.md` | `docs/features/F-017-shipping/PLAN.md` |
| F-018 | Reporting, operational dashboards, exports | P2 | Proposed | F-024, F-015 | `docs/features/F-018-reporting/SPEC.md` | `docs/features/F-018-reporting/PLAN.md` |
| F-019 | Production hardening, backup/restore, observability, security review | P0 | Proposed | F-001–F-015, F-020 | `docs/features/F-019-production-readiness/SPEC.md` | `docs/features/F-019-production-readiness/PLAN.md` |
| F-020 | Role-based access control and seller/admin authorization | P0 | Proposed | F-002, F-003 | `docs/features/F-020-rbac/SPEC.md` | `docs/features/F-020-rbac/PLAN.md` |
| F-021 | Auth pages UI redesign (nav, hero, responsive form card) | P3 | Done | F-002 | `docs/features/F-021-auth-ui-redesign/SPEC.md` | `docs/features/F-021-auth-ui-redesign/PLAN.md` |
| F-022 | Persian RTL auth UI (Vazirmatn, Farsi text, Digikala-inspired layout) | P3 | Done | F-021 | `docs/features/F-022-persian-auth-ui/SPEC.md` | `docs/features/F-022-persian-auth-ui/PLAN.md` |
| F-023 | Post-login redirect & role dashboards | P2 | Done | F-002, F-003, F-004 | `docs/features/F-023-post-login-dashboard/SPEC.md` | `docs/features/F-023-post-login-dashboard/PLAN.md` |
| F-024 | Order lifecycle, transactional stock validation, idempotency (moved from F-010) | P0 | Proposed | F-002, F-004, F-006, F-009 | `docs/features/F-024-orders/SPEC.md` | `docs/features/F-024-orders/PLAN.md` |
| F-025 | Admin panel UI redesign (RTL sidebar, stat cards, tables) | P3 | Done | F-010 | `docs/features/F-025-admin-ui-redesign/SPEC.md` | `docs/features/F-025-admin-ui-redesign/PLAN.md` |
| F-026 | SRS dashboard alignment (role stats, panels, preview states) | P2 | Done | F-003, F-004, F-010 | `docs/features/F-026-srs-analysis/SPEC.md` | `docs/features/F-026-srs-analysis/PLAN.md` |
| F-027 | Detailed SRS user journeys (Buyer, Seller, Admin) | P3 | Done | F-026 | `docs/features/F-027-user-journeys/SPEC.md` | `docs/features/F-027-user-journeys/PLAN.md` |
| F-028 | Playwright E2E tests for the three documented journeys | P2 | Done | F-027 | `docs/features/F-028-playwright-e2e/SPEC.md` | `docs/features/F-028-playwright-e2e/PLAN.md` |
| F-029 | Advanced marketplace upgrade (UI/UX, catalog, AI, hardening) | P1 | Done | F-027, F-028 | `docs/features/F-029-advanced-marketplace/SPEC.md` | `docs/features/F-029-advanced-marketplace/PLAN.md` |
| F-030 | RBAC enforcement regression + test-plan mapping | P0 | Done | F-002, F-003, F-004, F-010 | `docs/features/F-030-rbac-enforcement/SPEC.md` | `docs/features/F-030-rbac-enforcement/PLAN.md` |
| F-031 | Strict RBAC, Super Admin seed, admin product removal | P0 | Done | F-030 | `docs/features/F-031-strict-rbac/SPEC.md` | `docs/features/F-031-strict-rbac/PLAN.md` |
| F-032 | Coupon codes: admin management + cart apply | P1 | Done | F-004, F-010, F-031 | `docs/features/F-032-coupons/SPEC.md` | `docs/features/F-032-coupons/PLAN.md` |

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
| 2026-11-27 | F-021 intake approved as UI-only redesign of Login/Register; no behavior, API, or data changes. |
| 2026-11-27 | F-021 completed: shared AuthLayout (top nav, hero, form card), modern responsive CSS, redesigned Login/Register. All 34 frontend tests and production build pass; existing auth behavior unchanged. |
| 2026-11-27 | F-022 intake approved: RTL/Farsi auth UI; visible-text assertions updated to Persian, behavior/selectors unchanged. |
| 2026-11-27 | F-022 completed: global RTL + Vazirmatn font, Persian nav/hero/forms/alerts on auth pages, App header translated. All 34 frontend tests and production build pass. Other feature pages remain English (follow-up). |
| 2026-11-27 | Bug fix: frontend API base URL default corrected from `localhost` to `127.0.0.1:8000/api/v1`; added `.env.example` and 3 URL-contract tests (37 frontend tests pass, build clean). |
| 2026-11-27 | Follow-up bug fix: base URL is now hardcoded (no `VITE_API_BASE_URL` override) because a stale env value still redirected requests to `/v1/models`. Removed `.env.example`; added a regression test proving env vars cannot override the URL. 38 frontend tests pass, build clean. |
| 2026-11-27 | Bug fix: added CORSMiddleware to `backend/app/main.py` for browser preflight requests from localhost/127.0.0.1 ports 5173/5174; auth router prefix and POST methods verified. 9 new CORS contract tests; 140 backend tests pass. |
| 2026-11-27 | F-023 intake created for role-aware post-login redirect and dashboards; approval pending. |
| 2026-11-27 | F-023 completed: role-based redirect after login/register (auto-login on register), buyer and seller dashboards, shared auth-aware navbar with display name and logout. 45 frontend tests pass; build clean. |
| 2026-11-28 | Admin Panel intake approved as F-010: one-time seed script for admin, new sellers start pending with admin approval, Orders tab placeholder, Order lifecycle moved to F-024. ADR-0006 accepted. |
| 2026-11-28 | F-010 completed with TDD: admin role + require_admin dependency, admin users/sellers/products listing, seller approve/reject with audit log (migration 0004), seed_admin script, Farsi admin dashboard with sidebar and admin-only route guard. New sellers start pending. 153 backend + 52 frontend tests pass; migrations verified on SQLite; build clean. PostgreSQL verification still pending. |
| 2026-11-28 | Bug fix: removed duplicate AppNavbar from AuthLayout; navbar now renders once via App.vue on all routes. Added App-shell regression tests for /login and /register. 54 frontend tests pass, build clean. |
| 2026-11-29 | F-025 completed: modern RTL admin dashboard with 5-item icon sidebar, stat cards, searchable/paginated data tables, responsive styles, Vazirmatn typography. All existing admin selectors/behavior preserved. 58 frontend tests pass, build clean. |
| 2026-11-29 | Typography refinement: base font-size set to 14px; scaled down hero/card/admin/dashboard headings, stat-card values, table text, sidebar links, badges and pagination. RTL and responsive breakpoints unchanged. 58 frontend tests pass, build clean. |
| 2026-12-03 | F-026 intake: SRS role analysis saved to `docs/features/F-026-srs-analysis/SRS_ANALYSIS.md`; dashboards to gain SRS-aligned stats/panels with preview data where order/cart APIs do not exist. |
| 2026-12-03 | F-026 completed: role-by-role SRS inventory + 5 improvements documented; buyer/seller dashboards gained SRS stat cards and quick actions, admin gained FR-ADM-011 metrics and approval/audit attention panel. Preview badges mark mock values. 61 frontend tests pass, build clean. |
| 2026-12-03 | F-027 completed: detailed step-by-step Buyer, Seller, and Admin journeys saved to `docs/features/F-027-user-journeys/USER_JOURNEYS.md`, with happy/alternative/failure paths, UI routes, SRS FR traceability, and implemented-vs-planned status labels. Documentation-only; all tests remain green. |
| 2026-12-03 | F-028 completed: AGENTS.md now mandates Playwright E2E tests for new journeys; added `frontend/playwright.config.ts`, `frontend/e2e/{buyer,seller,admin}.spec.ts`, `test:e2e` scripts and dependencies. Config uses system Microsoft Edge (`channel: 'msedge'`) and `testIdAttribute: 'data-test'`. All 3 E2E specs passed against local services; backend 153 + frontend 61 tests pass; build clean. |
| 2026-12-11 | Merged requested CSS utilities into existing RTL theme: JetBrains Mono for numeric classes, `.font-mono-num`, `.tabular-nums`, shimmer keyframes, `.skeleton-shimmer`, dark variant, reduced-motion guard. No Tailwind dependency added. 61 frontend tests and build pass. |
| 2026-12-11 | F-029 approved for phase-by-phase delivery; ADR-0007 accepted for server-side Gemini integration; Phase 2 will add real product discount fields via migration. |
| 2026-12-11 | F-029 Phase 1 done: skeleton cards in catalog/seller dashboard, persisted dark mode with navbar toggle, hover/transition polish, 360px-responsive nav. 65 frontend tests pass, build clean. |
| 2026-12-11 | F-029 Phase 2 done: toast system wired to product actions; real discount_price/discount_currency fields (migration 0005) with API/filter support; debounced catalog search, discount filter, load-more pagination and discount badges. Backend 155 + frontend 69 tests pass; build clean. |
| 2026-12-11 | Converted the provided React skeleton designs into Vue SFCs (`ProductCardSkeleton.vue`, `ProductDetailSkeleton.vue`), wired into catalog/detail loading states, with matching CSS and working `skeleton-shimmer` in light/dark mode. |
| 2026-12-11 | Fixed catalog test debounce-timer leak: catalog wrappers are now unmounted after each test so `onUnmounted` clears the timer; removed fake-timer workaround. 70 frontend tests pass, build clean. |
| 2026-12-11 | Recorded exact Buyer AI assistant system-instruction logic in F-029 SPEC and ADR-0007: real catalog only, exact Tomans prices, discount percentages, honest out-of-stock reporting. Toman conversion source (D-4) pending decision before Phase 3. |
| 2026-12-12 | F-029 Phase 3 done: server-side Gemini adapter with local fallback, Toman env rates, tested system instruction (real catalog/exact Toman/discount/out-of-stock), `/api/v1/ai/chat` + `/description`, seller description button, global buyer assistant widget. Backend 163 + frontend 72 tests pass; build clean. |
| 2026-12-12 | F-029 Phase 4 done / feature complete: security review (role/ownership checks, rate limits, no key leakage, audit), router metadata + Product JSON-LD with honest availability. Backend 164 + frontend 76 tests pass; build clean. |
| 2026-12-13 | F-030 Step 1 done: added 7 backend RBAC security regression tests (anonymous 401, non-admin 403, cross-seller 403, DB-authoritative admin role, no password hashes). Created docs/test-plan.md. Full backend suite 171 passed; no production change required. |
| 2026-12-13 | F-030 Step 2 done: ADR-0008; Alembic 0006 adds users.full_name/seller_id, orders with buyer_user_id, order_items snapshots and composite indexes; orders domain + repository with 8 new tests. Backend 179 + frontend 76 tests pass; migration upgrade/downgrade verified. |
| 2026-12-13 | F-030 Step 3 done: Playwright E2E covers login, seller adds product, admin approves seller; all 3 specs pass with msedge. Backend 179 + frontend 76 tests pass. |
| 2026-12-13 | Added Mermaid flowchart diagrams for the Buyer, Seller, and Admin journeys in `docs/features/F-027-user-journeys/USER_JOURNEYS.md`; tables and narratives retained. |
| 2026-12-13 | F-031 done: strict RBAC with Super Admin seed script (password from env), buyer-only default role, admin product removal endpoint + audit, admin-only navbar link, 7 new tests. Backend 184 + frontend 78 tests pass; build clean. |
| 2026-12-13 | Database cleanup: added `scripts/cleanup_test_users.py`, removed 11 `@example.com` test users and 1 extra admin account, with their seller profiles/products; backup saved before deletion. Only zariemahdiyeh@gmail.com remains; audit logs preserved. |
| 2026-12-13 | F-032 done: coupons table (`0007`), admin create/list/deactivate, buyer apply-coupon, client-side cart page, docs, 8 backend + 3 frontend tests; backend 192 + frontend 81 tests pass. |
| 2026-12-16 | Bug fix (F-032): admin coupon creation rejected `12/14/2026` because the backend only accepted ISO dates and the UI hid the validation message. `parse_expiry` now accepts `YYYY-MM-DD`, `YYYY/MM/DD`, `MM/DD/YYYY` and normalizes to ISO; the admin form shows the server message and requires a non-empty expiry. 3 backend + 2 frontend regression tests; backend 195 + frontend 83 pass; build clean. |
| 2026-12-16 | F-032 rule approved: past expiry dates are rejected at creation (422 with clear message) and the admin date picker has `min=today` plus a client-side Persian warning. 2 backend + 2 frontend regression tests; backend 197 + frontend 85 pass; build clean. |
| 2026-12-16 | Diagnosed reported `off`/20/`2026-12-30` creation failure: payload types were correct; local `marketplace.db` was still at Alembic `0006`, so `/admin/coupons` returned 500 with a plain body that the UI rendered as a generic error. Applied `0007_create_coupons` locally (verified 201 for the exact payload, then removed the test coupon). Added API error logging (status + envelope only) and hardened `apiErrorMessage` for `detail`/status-only failures. 5 frontend tests; backend 197 + frontend 90 pass; build clean. |
