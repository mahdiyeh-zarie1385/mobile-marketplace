# Implementation Plan — F-030 RBAC Enforcement Regression

- Status: In Progress
- Related SPEC: `SPEC.md`

## Steps (as requested by user)
1. **Step 1 (this step):** add backend RBAC security tests; run pytest.
2. Step 2 (in progress): add user columns, orders/order_items tables, indexes, domain entities, repository port/adapter, and tests.
3. Step 3: implement `docs/test-plan.md` E2E flows (login, seller adds product, admin approves seller).

## Completion (Step 1)
- [x] Security tests written (7 new tests covering FR-RBAC-001…005).
- [x] Full backend suite passes: 171 tests.
- No production behavior change was needed — existing FastAPI dependencies already enforced the documented RBAC boundaries; this step proves it with regression tests.

## Completion (Step 2)
- [x] ADR-0008 accepted for orders schema and buyer ownership.
- [x] Alembic `0006_orders_and_user_alignment`: user `full_name` / `seller_id`, `orders`, `order_items`, composite indexes; upgrade/downgrade verified on SQLite.
- [x] Order domain (`Order`, `OrderItem`), errors, repository port and SQLAlchemy adapter.
- [x] 8 new tests (6 domain + 2 repository); full backend suite 179 passed; frontend 76 passed.
- No order API/checkout/stock decrement in this step — those remain F-024.

## Completion (Step 3)
- [x] Extended `frontend/e2e/{buyer,seller,admin}.spec.ts` for login, seller-adds-product, and admin-approves-seller.
- [x] All 3 Playwright specs pass with system Microsoft Edge against local services.
- [x] Full suites remain green: backend 179, frontend 76.
