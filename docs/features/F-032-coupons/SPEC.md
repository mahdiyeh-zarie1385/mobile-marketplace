# Feature Specification — F-032 Coupon Codes

- Status: Approved — client-side cart and once-per-cart discount confirmed by product owner
- Owner: AI agent / product owner
- Related backlog item: `F-032`
- Related ADRs: none new (uses ADR-0001 modular monolith, ADR-0004 money, ADR-0006 admin access)

## 1. Objective
Add marketplace coupon codes: an admin-managed coupon table, a cart coupon-validation endpoint, a buyer cart page with coupon input, and documentation updates.

## 2. Scope
### Backend
- `coupons` table via Alembic: `code` (unique), `discount_percentage` (1..100), `is_active`, `expiry_date`, `created_at`, `updated_at`.
- Domain entity/validation, repository port + SQLAlchemy adapter.
- Admin-only endpoints: create, list, deactivate coupons.
- `POST /api/v1/cart/apply-coupon`: validate code (active, not expired) and return discounted cart total.
### Frontend
- Admin dashboard "کوپنها" tab: create/list/deactivate coupon codes.
- Buyer cart page (new, client-side cart): enter code, Apply, see success with discounted price or error.
### Documentation
- Update `DATABASE-DESIGN.md` and `docs/features/F-027-user-journeys/USER_JOURNEYS.md`.
### Tests
- pytest unit/integration/security tests; Vitest component tests.

## 3. Business rules
- Coupon codes are normalized (trim + uppercase) and unique.
- Only `admin` role may create/list/deactivate coupons.
- Expired or inactive codes are rejected with a stable error code.
- Discount is computed with integer minor units; no float money arithmetic.
- One coupon per cart; no stacking in this increment.
- Cart contents do not reserve inventory (BR-005).

## 4. Acceptance criteria
1. Admin can create, view, and deactivate coupons; buyers cannot.
2. Buyer can apply a valid coupon and see the discounted total; invalid/expired codes show a clear error.
3. All backend/frontend tests remain green; new tests pass.
4. Docs updated and changes committed/pushed.

## 5. Open decisions
- **Q-1:** Cart representation: client-side/local cart (recommended) vs full persisted backend cart (larger scope).
- **Q-2:** Coupon applies to entire cart once (recommended) vs per-item/stackable rules.
