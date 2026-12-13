# Implementation Plan — F-031 Strict RBAC & Super Admin

- Status: Done (2026-12-13)
- Related SPEC: `SPEC.md`

## TDD steps
1. Write backend tests: super-admin seeding, default buyer role, admin product removal + 403 cases.
2. Write frontend navbar test: admin link only for admins; admin product remove button calls API.
3. Implement backend script/use case/endpoint and frontend guards/buttons.
4. Run backend/frontend suites; commit and push.

## Security note
The super-admin password is read from `SUPER_ADMIN_PASSWORD` at runtime; no credential is committed.

## Completion
- [x] 5 new backend tests and 2 new frontend tests observed failing before implementation, then passing.
- [x] Backend 184 passed; frontend 78 passed; build clean.
- [x] Changes committed and pushed to `mahdiyeh_hw2`.
