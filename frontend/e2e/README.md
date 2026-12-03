# Playwright E2E tests

These tests cover the primary paths documented in
`docs/features/F-027-user-journeys/USER_JOURNEYS.md`.

## Run locally

1. Start the backend (FastAPI) at `http://127.0.0.1:8000`.
2. Start the frontend at `http://127.0.0.1:5173`.
3. No browser download is needed: the config uses `channel: 'msedge'` and
   launches the system-installed Microsoft Edge.
4. Run: `npm run test:e2e` (or `npm run test:e2e:ui`).

## Configuration

- `E2E_BASE_URL` overrides the frontend URL (default `http://127.0.0.1:5173`).
- `E2E_ADMIN_EMAIL` / `E2E_ADMIN_PASSWORD` are required for `admin.spec.ts`;
  that spec is skipped when they are absent.
- Buyer/Seller specs generate unique email addresses per run.

The frontend API client is hardcoded to `http://127.0.0.1:8000/api/v1`, so no
`.env` file is needed for local E2E runs.
