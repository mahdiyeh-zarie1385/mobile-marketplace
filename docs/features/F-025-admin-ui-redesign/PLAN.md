# Implementation Plan — F-025 Admin Panel UI Redesign

- Status: Done (2026-11-29)
- Related SPEC: `SPEC.md`

## Approach
Rewrite `AdminDashboardPage.vue` template with a sidebar, stat cards, and table components; extend `main.css`. Keep `<script setup>` behavior and all existing selectors.

## TDD steps
1. Add tests for stat cards, search, pagination, and overview tab (Red).
2. Implement template/styles (Green).
3. Run frontend tests and build.
4. Mark F-025 Done.

## Completion
- [x] Red observed (4 failures: missing overview/search/pagination/stat-card selectors).
- [x] Tests pass (58 frontend tests across 15 files).
- [x] Build passes (`vue-tsc --noEmit` + Vite build).
- [x] Task-List updated (F-025 Done).
