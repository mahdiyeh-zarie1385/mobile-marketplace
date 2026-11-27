# Feature Specification — F-021 Auth Pages UI Redesign

- Status: Approved (explicit user request, UI-only change)
- Owner: AI agent / product owner
- Related backlog item: `F-021`
- Related ADRs: none (no architecture, data, or security boundary changes)

## 1. Problem and objective

The Login and Register pages are visually basic. Redesign them into a modern, responsive, professional e-commerce auth experience that matches the Mobile Accessories Marketplace brand.

## 2. Actors and permissions

Unchanged from F-002: public visitors access both pages; behavior and authorization remain backend-authoritative.

## 3. Scope

### In scope
- Shared `AuthLayout` with top navigation showing "Mobile Accessories Marketplace", a welcoming hero section, and a form card.
- Modern responsive CSS (desktop two-column, mobile stacked).
- Clean inputs, primary buttons, accessible labels, visible focus states.
- Professional font stack.

### Out of scope
- Any change to validation rules, API calls, store logic, error mapping, routes, or tests' existing selectors.

## 4. Functional requirements

- **FR-UI-001:** Existing `name`, `id`, `data-test`, label text, success text, and submit behavior shall remain unchanged.
- **FR-UI-002:** Both pages shall render a top navigation bar with the marketplace name.
- **FR-UI-003:** Both pages shall render a hero section and a visually distinct form card.
- **FR-UI-004:** Layout shall be responsive down to 360px viewport width.

## 5. Acceptance criteria

1. Existing auth Vitest tests pass unchanged.
2. New layout tests confirm nav, hero, and form card exist on both pages.
3. `npm run build` (type check + bundle) passes.

## 6. Test strategy

Vitest component tests for layout elements; existing behavior tests remain the regression suite.
