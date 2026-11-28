# Feature Specification — F-010 Admin Panel

- Status: Approved
- Owner: AI agent / product owner
- Related backlog item: `F-010` (Admin Panel). The former Order lifecycle scope is preserved as `F-024`; dependencies repointed.
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0005-authentication-strategy.md`, `docs/adr/0006-admin-role-and-access.md` (draft)

## 1. Problem and objective

The platform needs an administrator area to govern users, sellers, products, and (when available) orders. This feature adds a dedicated `admin` role, read-only admin listings, seller approval actions, and a Vue admin dashboard with a sidebar. All admin operations must be enforced server-side.

## 2. Actors and permissions

- **Administrator:** an authenticated active user whose roles include `admin`. May list users, sellers/products, and approve/reject sellers.
- **Buyer/Seller:** must be denied all admin endpoints with HTTP 403 and must not see the admin route.
- **Public visitor:** denied with HTTP 401 on admin endpoints.
- **Forbidden:** self-promotion to admin; admin role granted through public registration or profile update.

## 3. User journeys

### Admin
1. Admin signs in; JWT contains the `admin` role.
2. Admin navigates to `/admin` (or is redirected there by role).
3. Sidebar selects Users, Sellers, Products, or Orders.
4. Admin lists records and can approve/reject a pending seller.
5. Every privileged action is audited.

### Seller
1. Seller registers and creates a profile (status depends on Q-3).
2. If pending, the seller is not publicly visible until an administrator approves the profile.

## 4. Scope

### In scope
- `admin` role constant and server-side authorization dependency.
- Admin endpoints: list users, list sellers, list products, approve/reject seller, audit log entries.
- Admin role provisioning via a controlled seed/bootstrap mechanism (Q-2).
- Vue `AdminDashboardPage.vue` with sidebar sections Users, Sellers, Products, Orders.
- Route guard requiring the `admin` role.
- pytest and Vitest tests written before implementation.

### Out of scope
- Order management implementation (no Order entity exists yet); Orders sidebar is a placeholder unless Q-4 says otherwise.
- Platform settings, announcements, refunds, and reporting beyond the listed endpoints.
- Changing buyer/seller self-service flows except seller status if Q-3 approves it.

## 5. Functional requirements

- **FR-ADM-001 (Must):** Only users with role `admin` may access admin endpoints.
- **FR-ADM-002 (Must):** `GET /api/v1/admin/users` returns paginated user summaries (no password hashes).
- **FR-ADM-003 (Must):** `GET /api/v1/admin/sellers` returns paginated seller profiles.
- **FR-ADM-004 (Must):** `GET /api/v1/admin/products` returns paginated products across all sellers.
- **FR-ADM-005 (Must):** `POST /api/v1/admin/sellers/{id}/approve` and `/reject` change seller status and write an audit entry.
- **FR-ADM-006 (Must):** Non-admin authenticated users receive HTTP 403; unauthenticated receive 401.
- **FR-ADM-007 (Must):** Frontend route `/admin` requires role `admin`; otherwise redirect to `/dashboard` or `/login`.
- **FR-ADM-008 (Must):** Admin responses use explicit schemas; no password hashes, tokens, or private contact data beyond what the admin view allows.
- **FR-ADM-009 (Should):** Sidebar sections Users, Sellers, Products, Orders with loading/empty/error states.

## 6. Business rules and invariants

- **BR-ADM-001:** Admin role is assigned only via the approved bootstrap mechanism, never via public endpoints.
- **BR-ADM-002:** An admin cannot modify another admin through this feature (no role-change endpoint).
- **BR-ADM-003:** Approve/reject is idempotent for the target state and always audited with actor, timestamp, action, target, and reason.
- **BR-ADM-004:** Rejected sellers remain in the database with `status = rejected`; their products are not publicly visible.
- **BR-ADM-005:** Public catalog continues to show only `published` sellers' active products.
- **BR-ADM-006:** Authorization is derived from persisted user roles on every request, not from a client-supplied flag.

## 7. UX/API behavior

- Routes: `/admin` (shell), optional child routes `/admin/users`, `/admin/sellers`, `/admin/products`, `/admin/orders`.
- Sidebar with four sections; content panels render lists from the admin API; Orders shows a placeholder if Q-4 allows.
- Error envelope consistent with existing endpoints; codes `ADMIN_FORBIDDEN`, `ADMIN_NOT_FOUND`, `VALIDATION_ERROR`, `AUTH_INVALID_TOKEN`.

## 8. Data impact

- New `audit_logs` table (id, actor_user_id, action, target_type, target_id, reason, created_at) and Alembic revision.
- Possible new seller statuses `pending`/`rejected` if Q-3 approves (schema status column is a string, so no column change, but default changes and a migration may backfill existing rows).
- Existing user roles JSON is extended with `admin` only through the bootstrap mechanism.

## 9. Security and privacy

- No public endpoint may grant `admin`.
- Admin endpoints use a dedicated dependency checking `admin` in persisted roles.
- Admin user list excludes password hashes and tokens.
- Audit all privileged state changes.

## 10. Edge cases

- Admin token issued before role was granted: role is read from persisted user on each request, so newly promoted admins work with an existing token.
- Disabled admin: denied.
- Approve already-approved seller: idempotent success with no duplicate audit entry.
- Reject with missing reason: HTTP 422.
- Empty lists/pagination beyond end: empty items with correct total.
- Non-admin navigating directly to `/admin`: redirected.

## 11. Acceptance criteria

1. Admin endpoints return 200 for admin and 403 for buyer/seller, 401 anonymous.
2. User list contains no password hashes.
3. Approve/reject changes seller status and creates exactly one audit record per state change.
4. Open questions resolved and reflected in docs/ADR before implementation.
5. Frontend admin route guard tests pass.
6. All existing tests remain green; build passes.

## 12. Test strategy

- Unit: role check dependency, seller state transitions, audit service.
- Integration: repository and API authorization tests on SQLite; PostgreSQL verification flagged.
- Frontend: Vitest route-guard and dashboard/sidebar tests.
- Security: attempts by buyer/seller/anonymous to access admin API and route.

## 13. Dependencies and resolved decisions

- **D-1:** Feature ID is `F-010`; Order lifecycle is tracked as `F-024` and downstream dependencies are repointed.
- **D-2:** First administrator is provisioned by a one-time operator seed script using `ADMIN_EMAIL`; no public endpoint grants `admin`.
- **D-3:** New seller profiles start `pending`; only admin approval publishes them. Rejection sets `rejected`. Existing published profiles remain published.
- **D-4:** The Orders sidebar section is a placeholder; no Order entity is implemented here.
- **D-5:** SPEC.md, PLAN.md, and ADR-0006 are approved for TDD implementation.

## 14. Definition of Ready

- [x] Task-List entry with final unique ID exists (`F-010`).
- [x] SPEC/PLAN/ADR reviewed and approved.
- [x] Acceptance criteria testable.
- [x] Data/API/security implications identified.
- [x] Test strategy defined.
