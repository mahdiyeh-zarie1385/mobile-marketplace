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
- **Expiry parsing (bug fix 2026-12-16):** the create endpoint accepts `YYYY-MM-DD` (canonical), `YYYY/MM/DD`, and `MM/DD/YYYY` (e.g. `12/14/2026`) and stores the normalized ISO date. Anything else returns 422 `VALIDATION_ERROR` with the message `Expiry date must be YYYY-MM-DD, YYYY/MM/DD or MM/DD/YYYY.`. Ambiguous `DD/MM/YYYY` is deliberately not accepted.
- **No past expiry (approved 2026-12-16):** `expiry_date < today` is rejected with 422 `VALIDATION_ERROR` and the message `Expiry date must be today or in the future.` An expiry equal to today is allowed because `is_usable()` uses `>=`.
- The admin form requires a non-empty expiry, sets `min` on the date picker to today, blocks earlier dates client-side with a Persian warning, and displays the server's validation message instead of a generic failure.
- Discount is computed with integer minor units; no float money arithmetic.
- One coupon per cart; no stacking in this increment.
- Cart contents do not reserve inventory (BR-005).

## 4. Acceptance criteria
1. Admin can create, view, and deactivate coupons; buyers cannot.
2. Buyer can apply a valid coupon and see the discounted total; invalid/expired codes show a clear error.
3. All backend/frontend tests remain green; new tests pass.
4. Docs updated and changes committed/pushed.

## 5. Decisions (approved)
- **D-1:** Client-side/local cart (Pinia + `localStorage`); no persisted backend cart in this increment.
- **D-2:** One coupon applies to the entire cart once; no stacking or per-item selection.

## 6. Decisions log
- **D-3 (2026-12-16):** past expiry dates are rejected at creation in both layers. Backend is authoritative; the frontend warning and `min` attribute are usability only.
