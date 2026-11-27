# Implementation Plan — F-021 Auth Pages UI Redesign

- Status: Done (2026-11-27)
- Related SPEC: `SPEC.md`

## 1. Approach
Add a reusable `AuthLayout.vue` component and a global stylesheet imported from `main.ts`. Rewrite Login/Register templates to use the layout without touching their `<script setup>` behavior.

## 2. Ordered tasks (TDD)
1. Write `frontend/tests/auth/layout.spec.ts` asserting nav, hero, and card (Red).
2. Create `AuthLayout.vue` and `styles/main.css`; import stylesheet in `main.ts`; update both page templates (Green).
3. Run Vitest and `npm run build`.
4. Mark F-021 Done and update Task-List.

## 3. Rollback
Revert the two page templates and remove the layout/stylesheet; no data or API impact.

## 4. Completion checklist
- [x] Red tests observed (2 failures: missing nav/hero/card).
- [x] Green tests pass (34 frontend tests; existing auth behavior tests unchanged and passing).
- [x] Build passes (`vue-tsc --noEmit` + Vite build, CSS bundle emitted).
- [x] Task-List updated (F-021 Done).
