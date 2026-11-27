# Implementation Plan — F-023 Post-Login Redirect & Dashboards

- Status: Approved — In Progress
- Related SPEC: `SPEC.md`

## 1. Approach
Add a `redirectAfterAuth` helper based on `store.user.roles`, two dashboard pages, guarded routes, and an auth-aware top navbar shared via App.vue. Update Login/Register templates minimally to call the helper after success.

## 2. Ordered tasks (TDD)
1. Write tests for redirect helper, dashboards, and navbar (Red).
2. Implement helper, pages, router entries, and navbar (Green).
3. Run all frontend tests and build.
4. Mark F-023 Done and update Task-List.

## 3. Rollback
Revert the listed frontend files; no backend/data impact.

## 4. Completion checklist
- [x] Red observed (3 failed suites + 3 failed assertions).
- [x] Tests pass (45 frontend tests across 12 files).
- [x] Build passes (`vue-tsc --noEmit` + Vite build).
- [x] Task-List updated (F-023 Done).
