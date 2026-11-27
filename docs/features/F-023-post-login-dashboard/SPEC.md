# Feature Specification — F-023 Post-Login Redirect & Dashboards

- Status: Approved
- Owner: AI agent / product owner
- Related backlog item: `F-023`
- Related ADRs: none (frontend routing/UI only)

## Decisions

- **D-1:** Registration auto-logs in with the submitted credentials, then redirects to the same role dashboard as login.
- **D-2:** Buyers land on a dedicated `/dashboard` page with a link to `/products`.
- **D-3:** Sellers land on `/seller/dashboard` showing their seller profile and products.
- **D-4:** Navbar shows the seller's `shop_name` for sellers (loaded from the seller profile) and the email local part for buyers; a Logout button clears auth state and returns to `/login`.

## 1. Problem and objective

After successful login the user stays on the login page. Users need role-aware post-auth navigation: sellers land on a seller dashboard with their profile and products; buyers land on a customer dashboard/shop entry point. The navbar must reflect the signed-in user and offer logout.

## 2. Actors and permissions

- **Buyer:** redirected to the customer dashboard after login; may browse the catalog.
- **Seller:** redirected to the seller dashboard after login; may manage profile and products.
- **Unauthenticated visitor:** protected dashboard routes redirect to login (UX guard only; backend remains authoritative).

## 3. Scope

### In scope
- `DashboardPage.vue` (buyer) and `SellerDashboardPage.vue` (seller profile + products).
- Role-based redirect helper used by Login/Register pages.
- Navbar user name + logout button when authenticated.
- Router entries and guards for dashboard routes.
- Vitest tests for redirects, dashboards, and navbar.

### Out of scope
- Backend changes, token/session changes, role assignment changes.
- Full seller analytics or order management (later features).

## 4. Requirements

- **FR-UI-001:** After successful login, the app shall navigate to `/seller/dashboard` when roles include `seller`, otherwise to `/dashboard`.
- **FR-UI-002:** After successful registration, the app shall navigate as in FR-UI-001 (open question: auto-login vs login page).
- **FR-UI-003:** The seller dashboard shall show the seller's profile and their product list.
- **FR-UI-004:** The customer dashboard shall show a welcome panel and a link to the catalog.
- **FR-UI-005:** The navbar shall show the signed-in user's display name and a logout button.
- **FR-UI-006:** Logout shall clear the auth store and return to `/login`.

## 5. Acceptance criteria

1. Login tests assert `router.push` called with the correct role-based path.
2. Dashboard component tests pass for both dashboards.
3. Navbar tests confirm name and logout behavior.
4. All existing frontend tests remain green; build passes.

## 6. Test strategy

Vitest with mocked API/store/router; keep existing selectors and behavior.
