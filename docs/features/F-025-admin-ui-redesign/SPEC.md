# Feature Specification — F-025 Admin Panel UI Redesign

- Status: Approved (explicit UI-only request)
- Related backlog item: `F-025`
- Related ADRs: none

## 1. Objective
Redesign the admin panel into a modern RTL dashboard similar to Digikala's seller/admin panel, without changing admin behavior or API calls.

## 2. Scope
- Right-side RTL sidebar with icons: Dashboard/Home, Users, Sellers, Products, Orders.
- Stat cards (total users, total products, pending sellers, orders) using mock data when backend totals are unavailable.
- Modern data tables with client-side search and pagination UI for users/products/sellers.
- Responsive layout and Vazirmatn font.
- Keep existing `data-test` selectors, default panel, and API calls unchanged.

## 3. Acceptance criteria
1. All existing admin tests pass unchanged.
2. New tests confirm stat cards, search, pagination, and five sidebar items.
3. Build passes.
