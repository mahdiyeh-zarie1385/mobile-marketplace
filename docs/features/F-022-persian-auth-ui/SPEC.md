# Feature Specification — F-022 Persian RTL Auth UI

- Status: Approved (explicit user request, UI-only change)
- Owner: AI agent / product owner
- Related backlog item: `F-022`
- Related ADRs: none (no architecture, data, or security changes)

## 1. Problem and objective

Redesign the Login/Register experience as a professional Persian (Farsi) RTL e-commerce auth flow inspired by Digikala, while keeping all API/store/JWT behavior unchanged.

## 2. Scope

### In scope
- Global RTL direction (`dir="rtl"`, `lang="fa"`) and Persian font (Vazirmatn, Tahoma fallback).
- Persian top navigation with site name "مارکتپلیس لوازم جانبی موبایل".
- Persian hero, form labels, buttons, alerts, and footer on both auth pages.
- Modern CSS with gradients, shadows, clean inputs, and responsive breakpoints.
- Auth-specific Persian error messages; other modules keep their existing messages.

### Out of scope
- Changes to validation rules, API calls, JWT logic, routes, or backend.
- Full translation of catalog/seller/product pages (follow-up work).

## 3. Requirements

- **FR-UI-001:** `index.html` shall set `lang="fa"` and `dir="rtl"`.
- **FR-UI-002:** Both auth pages shall display Persian text for all user-facing strings.
- **FR-UI-003:** Existing `data-test` selectors, input names, and submit behavior shall remain unchanged.
- **FR-UI-004:** Auth error messages shall be rendered in Persian via an auth-specific mapper.
- **FR-UI-005:** Layout shall be responsive at 900px and 600px breakpoints.

## 4. Acceptance criteria

1. Auth layout tests assert Persian brand/hero/card.
2. Login/Register behavior tests pass with updated Persian expected strings.
3. All other frontend tests remain green.
4. `npm run build` passes.

## 5. Test strategy

Update existing Vitest string assertions to Persian; keep selectors and behavior assertions unchanged.
