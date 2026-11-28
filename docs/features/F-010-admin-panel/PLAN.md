# Implementation Plan — F-010 Admin Panel

- Status: Approved — In Progress
- Related SPEC: `SPEC.md`
- Related ADRs: `docs/adr/0001-modular-monolith.md`, `docs/adr/0002-database-environments.md`, `docs/adr/0005-authentication-strategy.md`, `docs/adr/0006-admin-role-and-access.md` (draft)

## 1. Implementation approach

Add an `admin` domain module with a role-check dependency, use cases for listing users/sellers/products and approving/rejecting sellers, an audit-log port/adapter, and FastAPI routers under `/api/v1/admin`. Frontend adds an admin dashboard page with a sidebar and an admin route guard.

**ADR required:** admin role assignment and privileged access change the security boundary; ADR-0006 is drafted for approval in Step 1.

## 2. Ordered tasks (TDD: Red → Green → Refactor)

### Step 0 — Intake
- Files: `Task-List.md`, `SPEC.md`, `PLAN.md`, `docs/adr/0006-admin-role-and-access.md`. Decisions D-1..D-5 applied.

### Step 1 — Role and authorization dependency
- Files: `backend/app/modules/admin/domain/roles.py`, `backend/app/api/dependencies.py`, tests for admin/non-admin failure modes.
- Red tests: admin allowed; buyer/seller 403; anonymous 401; disabled admin denied.
- Green: `require_admin` dependency reading persisted roles.

### Step 2 — Audit log
- Files: `backend/app/modules/admin/domain/audit.py`, ports, SQLAlchemy adapter, Alembic revision, integration tests.

### Step 3 — Admin use cases and API
- Files: `backend/app/modules/admin/application/*`, `backend/app/api/v1/admin.py`, schemas, `main.py`, API/contract tests.
- Endpoints: users, sellers, products, approve/reject seller.
- Red tests: pagination, field allow-lists, idempotent approve/reject, 403/401, audit records.

### Step 4 — Admin bootstrap mechanism
- Script/CLI or migration per Q-2; test that admin can be provisioned and that no public route grants admin.

### Step 5 — Frontend (tests first)
- Files: `frontend/tests/admin/*`, `frontend/src/modules/admin/pages/AdminDashboardPage.vue`, API client, router guard.
- Red tests: route guard, sidebar sections, list rendering, approve/reject action.

### Step 6 — Verification and docs
- Run backend and frontend suites, build, update Task-List/PLAN.

## 3. Database and migration plan

- New `audit_logs` table with actor/action/target/reason/timestamp; rollback drops only this table.
- Seller status default change only if Q-3 approves; backfill existing `published` rows accordingly.
- PostgreSQL verification required before release (no local instance currently).

## 4. Completion checklist

- [x] ID conflict and open questions resolved (F-010 active; orders moved to F-024).
- [x] SPEC/PLAN/ADR approved before implementation.
- [x] Red tests demonstrated before Green code (backend collection errors; frontend 2 failed suites + 1 failed assertion).
- [x] Backend and frontend tests pass (153 backend + 52 frontend).
- [x] Build passes; migration 0004 upgrade/downgrade verified on SQLite. PostgreSQL verification still pending (no local instance).
- [x] Task-List updated (F-010 Done).
