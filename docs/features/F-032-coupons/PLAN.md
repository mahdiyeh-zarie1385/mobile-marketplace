# Implementation Plan — F-032 Coupon Codes

- Status: Done
- Related SPEC: `SPEC.md`
- Approved decisions: client-side cart (Pinia + `localStorage`); one coupon per cart, no stacking.

## TDD steps
1. Backend tests: coupon validation, admin-only management, apply-coupon total calculation (Red).
2. Frontend tests: admin coupon tab, buyer cart coupon apply success/error (Red).
3. Implement migration/domain/repository/API + Vue pages/components (Green).
4. Update DATABASE-DESIGN.md and USER_JOURNEYS.md.
5. Run all suites; commit and push to `mahdiyeh_hw2`.

## Implementation notes
- Migration `0007_create_coupons` adds the `coupons` table with a 1–100% check constraint and unique `code`.
- Backend module `app/modules/coupons` follows the ports/adapters pattern; admin endpoints are under
  `/api/v1/admin/coupons`, buyer apply endpoint is `POST /api/v1/cart/apply-coupon`.
- Discount uses integer minor units with `Decimal` + `ROUND_HALF_UP`; no float money arithmetic.
- Frontend adds a client-side cart store, `/cart` page, navbar link, and the کوپنها admin tab.
- No new ADR: this reuses ADR-0001 (modular monolith), ADR-0004 (money), ADR-0005 (in-memory auth)
  and ADR-0006 (DB-authoritative admin role). No new system boundary, data strategy, or dependency.

## Completion
- [x] Red tests observed (backend import error; frontend missing CartPage import).
- [x] Green suites pass: backend 192 passed; frontend 81 passed across 20 files; `npm run build` clean.
- [x] Migration upgrade → downgrade → upgrade verified on a SQLite temp database.
- [x] Docs updated: `DATABASE-DESIGN.md` §6, `USER_JOURNEYS.md` buyer/admin steps and diagrams, README.
- [x] Playwright E2E spec added: `frontend/e2e/coupons.spec.ts` (admin create/deactivate + buyer apply success/error).
- [x] Committed and pushed to `mahdiyeh_hw2`.
- [x] Bug fix 2026-12-16: `parse_expiry` accepts ISO, `YYYY/MM/DD` and `MM/DD/YYYY`; admin form shows the server message and checks for an empty expiry. Regression tests: 3 backend + 2 frontend. Suites: backend 195 + frontend 83; build clean.
- [x] Past-expiry rule 2026-12-16: domain rejects `expiry_date < today` with a clear 422; admin date picker has `min=today` and a Persian client-side warning. Regression tests: 2 backend + 2 frontend (7 coupon frontend tests total). Suites: backend 197 + frontend 85; build clean.
- [x] Diagnostics 2026-12-16: reproduced the reported `off` / 20 / `2026-12-30` failure as a 500 caused by the local DB still being at revision `0006`. Applied `alembic upgrade head` to `0007_create_coupons` and verified the same POST returns 201. Added sanitized frontend console logging of API status + error envelope and made `apiErrorMessage` handle `detail` and status-only failures. 5 frontend regression tests; final suites: backend 197 + frontend 90; build clean.
