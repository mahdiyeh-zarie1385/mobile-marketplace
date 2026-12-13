# Feature Specification — F-030 RBAC Enforcement Regression

- Status: Approved (explicit user request, Step 1 of documentation-driven implementation)
- Owner: AI agent / product owner
- Related backlog item: `F-030`
- Related ADRs: `docs/adr/0005-authentication-strategy.md`, `docs/adr/0006-admin-role-and-access.md`

## 1. Objective
Prove that the FastAPI backend enforces the documented RBAC boundaries exactly: buyers cannot reach admin routes, non-admin sellers cannot reach admin routes, and sellers cannot modify another seller's products.

## 2. Scope
- Add explicit backend security regression tests for 401/403 behavior.
- Verify admin authorization is derived from persisted DB roles, not stale JWT claims.
- Verify seller product ownership on read/update/archive.
- No feature behavior changes are expected; this step hardens and documents existing enforcement.

## 3. Requirements
- **FR-RBAC-001:** Anonymous admin/product-mutation requests → 401 `AUTH_INVALID_TOKEN`.
- **FR-RBAC-002:** Buyer/seller admin requests → 403 `ADMIN_FORBIDDEN`.
- **FR-RBAC-003:** Seller A mutating/reading seller B's product → 403 `PRODUCT_FORBIDDEN` (or 404 for archived/unknown).
- **FR-RBAC-004:** Admin role granted in DB is honored even if the JWT roles claim is stale.
- **FR-RBAC-005:** User lists never expose `password_hash`.

## 4. Acceptance criteria
1. New tests for FR-RBAC-001…005 pass.
2. All existing backend tests remain green.
3. `docs/test-plan.md` records the three critical E2E flows from the request.

## 5. Step 2 — schema alignment (DATABASE-DESIGN.md §5)

- **FR-DB-001:** `users` gains `full_name` and nullable `seller_id` FK → `seller_profiles.id`; existing multi-role JSON is retained and documented as the relational `role` equivalent.
- **FR-DB-002:** New `orders` table with `buyer_user_id` FK → `users.id`, buyer snapshots, Toman `total_amount`, documented Persian status enum, and `created_at`.
- **FR-DB-003:** New `order_items` table with `order_id` FK (CASCADE), nullable `product_id` FK (SET NULL), immutable title/seller/unit-price snapshots, color, quantity.
- **FR-DB-004:** Indexes on `products(status, discount_percent)`, `products(seller_id, status)`, `products(category)`, `orders(status, created_at)`.
- **FR-DB-005:** Alembic revision is upgrade/downgrade safe; no order API is added in this step.
