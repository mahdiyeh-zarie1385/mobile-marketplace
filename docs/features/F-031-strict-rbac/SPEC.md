# Feature Specification — F-031 Strict RBAC & Super Admin

- Status: Approved (explicit user request)
- Owner: AI agent / product owner
- Related backlog item: `F-031`
- Related ADRs: `0005` (auth), `0006` (admin role), `0008` (orders/buyer ownership)

## 1. Objective
Establish strict, test-proven RBAC: buyers default to `buyer`, sellers operate only on their own resources, and the designated Super Admin has full marketplace monitoring and moderation control including product removal.

## 2. Requirements

- **FR-RBAC-101:** `scripts/seed_super_admin.py` creates/ensures the account `zariemahdiyeh@gmail.com` with `buyer` + `admin` roles. The password is supplied via `SUPER_ADMIN_PASSWORD` and is never stored in source control.
- **FR-RBAC-102:** New registrations always default to `("buyer",)`.
- **FR-RBAC-103:** Buyer/seller admin API access → 403 `ADMIN_FORBIDDEN`; anonymous → 401.
- **FR-RBAC-104:** Seller A cannot read/modify/archive Seller B's products → 403; seller endpoints require seller role + profile.
- **FR-RBAC-105:** Admin can list all users/sellers/products, approve/reject sellers, and remove inappropriate products marketplace-wide; all privileged actions are audited.
- **FR-RBAC-106:** Frontend hides admin navigation from non-admins and exposes it only to users whose roles include `admin`.

## 3. Non-goals
- No new role beyond `admin`; "Super Admin" is the designated admin account, not a separate role.
- No order fulfillment API changes.

## 4. Acceptance criteria
1. New RBAC tests pass, including super-admin seed logic and admin product removal.
2. All existing backend/frontend/E2E suites remain green.
3. Changes committed and pushed to `mahdiyeh_hw2`.
