# Implementation Plan — F-028 Playwright E2E Journeys

- Status: Done (2026-12-03)
- Related SPEC: `SPEC.md`

## Steps
1. Add mandatory AGENTS.md rule for journey-to-E2E traceability.
2. Add Playwright config, dependency, and `test:e2e` script.
3. Write buyer/seller/admin specs from USER_JOURNEYS.md primary paths.
4. Run existing unit/integration suites and build; E2E execution requires running services.

## Completion
- [x] AGENTS.md rule added.
- [x] Config + 3 specs written.
- [x] package.json updated.
- [x] Backend 153 tests, frontend 61 tests, build clean.
- [x] E2E specs executed with `channel: 'msedge'` against running services: 2 passed with generated users, admin passed after provisioning a temporary admin via `scripts/seed_admin.py`; 3/3 passed.
- [x] Config sets `testIdAttribute: 'data-test'` to match the Vue components' selectors.
