# Feature Specification — F-028 Playwright E2E Journeys

- Status: Done
- Related backlog item: `F-028`
- Related documents: `docs/features/F-027-user-journeys/USER_JOURNEYS.md`, `AGENTS.md` §4 mandatory rule

## 1. Objective
Add Playwright End-to-End tests for the Buyer, Seller, and Admin journeys documented in F-027, satisfying the new mandatory AGENTS.md rule.

## 2. Scope
- `frontend/playwright.config.ts`
- `frontend/e2e/buyer.spec.ts`, `seller.spec.ts`, `admin.spec.ts`
- `frontend/package.json` script + `@playwright/test` dev dependency
- AGENTS.md mandatory rule (already added)

## 3. Assumptions
- Backend runs at `http://127.0.0.1:8000` (hardcoded frontend API client).
- Frontend runs at `http://127.0.0.1:5173` (configurable via `E2E_BASE_URL`).
- Admin credentials supplied via `E2E_ADMIN_EMAIL` / `E2E_ADMIN_PASSWORD`.
- Tests are generated for local execution; browsers are not installed here by this task.

## 4. Acceptance criteria
1. One E2E spec per role covering the documented primary path.
2. `npm test` (Vitest) and backend pytest still pass.
3. `npm run build` passes.
