# Implementation Plan — F-022 Persian RTL Auth UI

- Status: Done (2026-11-27)
- Related SPEC: `SPEC.md`

## 1. Approach
Set RTL globally in `index.html`, switch the font to Vazirmatn, adapt the shared `AuthLayout` to Persian content and RTL-aware CSS, translate the two auth page templates, and add an auth-only Persian error mapper so other modules' tests remain unaffected.

## 2. Ordered tasks (TDD)
1. Update auth/layout/login/register test expectations to Persian (Red).
2. Update `index.html`, `main.css`, `AuthLayout.vue`, `App.vue`, both auth pages, and `src/core/errors.ts` (Green).
3. Run all frontend tests and build.
4. Mark F-022 Done and update Task-List.

## 3. Rollback
Revert the listed frontend files; no backend or data impact.

## 4. Completion checklist
- [x] Red observed (9 failures on expected English/Persian text).
- [x] All 34 frontend tests pass (behavior/selectors unchanged; text assertions updated to Persian).
- [x] Build passes (`vue-tsc --noEmit` + Vite build, RTL CSS bundled).
- [x] Task-List updated (F-022 Done).
