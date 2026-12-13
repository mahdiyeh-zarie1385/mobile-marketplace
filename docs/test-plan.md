# Test Plan — Critical E2E Flows

This plan maps the requested documentation-driven steps onto the current **Vue 3 + FastAPI** stack (the `DATABASE-DESIGN.md` file describes a separate Express/JSON-store project; its intent is adapted here).

## Step 1 — Backend RBAC enforcement (implemented in F-030)

| Case | Expected |
|---|---|
| Anonymous `GET /api/v1/admin/users` | 401 `AUTH_INVALID_TOKEN` |
| Buyer `GET /api/v1/admin/users` | 403 `ADMIN_FORBIDDEN` |
| Seller without admin role `GET /api/v1/admin/users` | 403 `ADMIN_FORBIDDEN` |
| Seller A reads/updates/archives Seller B's product | 403 `PRODUCT_FORBIDDEN` (404 if unknown/archived) |
| Buyer `POST /api/v1/products` | 403 `PRODUCT_FORBIDDEN` |
| Admin role in DB with stale JWT claim | Admin request allowed |
| Admin user list | No `password_hash` field |

## Step 2 — Database design mapping (next)

- `users` already exists via Alembic `0001_create_users` (id, email, Argon2id hash, status, roles, timestamps).
- `seller_profiles` (`0002`), `products` (`0003`), `audit_logs` (`0004`), product discount fields (`0005`).
- No `orders` table exists yet (order lifecycle is `F-024`); `buyerUserId` will be added when orders are implemented, as a FK to `users.id`.

## Step 3 — Playwright E2E critical flows — DONE

1. **Login (`e2e/buyer.spec.ts`):** register → redirect by role → logout → login → dashboard → public catalog.
2. **Seller adds product (`e2e/seller.spec.ts`):** register → login → create profile → re-login → `/seller/products/new` → fill form → success → product visible in seller list.
3. **Admin approves seller (`e2e/admin.spec.ts`):** API seeds a pending seller → admin login → `/admin` → Sellers tab → approve → status becomes `published`.

All 3 specs pass with `channel: 'msedge'` against locally running backend/frontend. Admin spec requires `E2E_ADMIN_EMAIL` / `E2E_ADMIN_PASSWORD`.

Existing specs: `frontend/e2e/buyer.spec.ts`, `seller.spec.ts`, `admin.spec.ts` (system Edge channel).

## Test commands

```powershell
cd backend; python -m pytest
cd frontend; npm test; npm run build; npm run test:e2e
```
