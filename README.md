# Mobile Phone Accessories Marketplace

**مارکتپلیس لوازم جانبی موبایل** — a professional, multi-seller e-commerce marketplace for phone accessories (cases, chargers, cables, audio, mounts, power banks).

The UI is fully **RTL/Persian (Vazirmatn)** and targets desktop, tablet, and mobile. The backend is authoritative for identity, ownership, pricing, inventory, and moderation. The project is built as a **modular monolith** with strict engineering gates, TDD, and architecture decision records — designed to be presentable as a complete university-level full-stack system.

---

## 1. Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | **Vue 3** + TypeScript + `<script setup>` | Composition API components |
| Build | **Vite 6**, `vue-tsc` | Dev server, production build, type checking |
| Routing | **Vue Router 4** | Public, seller, and admin routes with UX guards |
| State | **Pinia** | Auth, theme, toast state (no global server-state mirror) |
| Styling | Clean modern CSS | RTL layout, Vazirmatn font, dark mode, skeletons, animations |
| Backend | **Python + FastAPI** | Versioned REST API under `/api/v1` |
| Validation | **Pydantic v2** | Explicit request/response schemas |
| Persistence | **SQLAlchemy 2.x** + **Alembic** | Typed mappings, transactions, versioned migrations |
| Database | SQLite (local/tests), PostgreSQL (production target) | Local speed + production authority |
| AI | **Google Gemini** via server-side adapter + local fallback | Description generation + buyer assistant |
| Auth | Argon2id passwords, JWT access tokens | Bearer auth, roles: buyer / seller / admin |
| Testing | **pytest**, **Vitest + Vue Test Utils**, **Playwright** | Unit, integration, contract, component, E2E |
| E2E browser | System **Microsoft Edge** (`channel: 'msedge'`) | No Chromium download required |

---

## 2. Architecture

### 2.1 Modular monolith

One FastAPI application and one relational database, internally divided into explicit domain modules. This keeps transactions simple while preserving clean boundaries for future extraction. Microservices, event sourcing, and CQRS are explicitly out of scope (see `docs/adr/0001`).

Backend layers:

```
API layer        FastAPI routers, auth dependencies, response mapping, status codes
Application      Use cases, orchestration, transaction boundaries, authorization
Domain           Entities, value objects, policies, money/inventory invariants
Infrastructure   SQLAlchemy repositories, Gemini adapter, rate limiter, audit log
```

Domain modules: `identity`, `sellers`, `catalog`, `orders`, `coupons`, `admin`, `ai`, `notifications` (planned), `administration` (planned).

### 2.2 Important design decisions (ADRs)

- `0001` — Modular monolith and module boundaries.
- `0002` — SQLite for local development, PostgreSQL for production/concurrency.
- `0004` — Money stored as integer minor units + ISO 4217 currency; never float.
- `0005` — Short-lived JWT access tokens, in-memory browser storage, ADR-defined refresh strategy.
- `0006` — Admin role and privileged access; roles read from DB on every request.
- `0007` — Server-side Gemini integration; API key never reaches the frontend; local fallback and rate limits.
- `0008` — Orders schema and buyer ownership (`buyer_user_id`, snapshot line items, FK delete rules).

### 2.3 Cross-cutting rules

- **UTC instants** for timestamps; Persian UI formatting on the client.
- **Stable error envelope**: `{ "error": { "code", "message", "field_errors" } }`.
- **Server-side authorization** on every protected operation; route guards are UX only.
- **CORS** allows `localhost`/`127.0.0.1` ports 5173/5174 with credentials and all methods/headers.
- **Audit log** records privileged seller approval/rejection actions.
- **TDD** is mandatory; new user journeys must have Playwright E2E tests.

---

## 3. Roles and capabilities

| Capability | Buyer | Seller | Admin |
|---|---|---|---|
| Register / login / logout | ✅ | ✅ | ✅ |
| Role-based dashboards | `/dashboard` | `/seller/dashboard` | `/admin` |
| Public catalog, search, filters, pagination | ✅ | ✅ | ✅ |
| Product comparison | Planned (F-008) | — | — |
| Client-side cart & coupon apply | ✅ (F-032) | — | — |
| Checkout & persisted orders | Planned (F-009/F-024) | — | — |
| Seller profile creation/edit | — | ✅ | View |
| Product CRUD + discount fields | — | ✅ | View all |
| Seller approval / rejection | — | Pending state | ✅ |
| User / seller / product admin tables | — | — | ✅ |
| Coupon create / list / deactivate | — | — | ✅ (F-032) |
| AI description generator | — | ✅ | — |
| Buyer AI assistant | ✅ | ✅ | ✅ |

---

## 4. Implemented features

### 4.1 Core platform

- **Authentication (F-002):** unique-email registration, Argon2id hashing, JWT access tokens, generic login failures to prevent enumeration, rate limits, `/users/me`.
- **Seller profiles (F-003):** public slug, storefront, structured contact info, new profiles start `pending` until admin approval, atomic seller-role grant.
- **Product management (F-004):** seller-owned CRUD with soft archive, price + currency as minor units, non-negative stock, validated image URLs, ownership checks.
- **Public catalog (F-005):** search by title/description, category/price/currency/discount filters, pagination and load-more, published-seller-only visibility.
- **Admin panel (F-010):** admin-only API + `/admin` route, user/seller/product tables, approve/reject seller with audit records, operational metrics.
- **Dashboards (F-023/F-026):** role-aware post-login redirects; buyer, seller, and admin dashboards with SRS-aligned stats, quick actions, and attention panels.
- **Coupons (F-032):** admin-created discount codes with percentage, expiry, and active status; buyers apply one code per cart via `POST /api/v1/cart/apply-coupon`; exact minor-unit math and audited create/deactivate. client-side cart page at `/cart`. Expiry accepts `YYYY-MM-DD`, `YYYY/MM/DD` or `MM/DD/YYYY`, is stored as ISO, and cannot be in the past (the admin picker starts at today).

### 4.2 Advanced upgrade (F-029)

**Feature highlights:** **RBAC security** (401/403 enforcement with regression tests and DB-authoritative roles), **Playwright E2E** (login, seller adds product, admin approves seller), **Skeleton loading** (Digikala-style shimmer cards), **Dark mode** (persisted RTL theme), and the **Gemini AI Assistant** (catalog-grounded, Toman prices, honest stock reporting, server-side key isolation).

**Phase 1 — UI/UX**
- Fully responsive RTL layout down to 360px.
- Skeleton loading cards (`ProductCardSkeleton`, `ProductDetailSkeleton`) with shimmer animation and reduced-motion support.
- Persisted dark mode with navbar toggle and `prefers-color-scheme` fallback.
- Smooth hover/focus transitions on cards, buttons, and navigation.

**Phase 2 — Marketplace**
- Toast notification system for success/error feedback.
- Real discount fields (`discount_price_minor_units`, `discount_currency`) via Alembic `0005`, with exact discount-percentage calculation and filtering.
- Debounced live search, advanced filters, discount badges, and "Load more" pagination.

**Phase 3 — AI**
- Seller **"تولید هوشمند توضیحات"** button backed by `POST /api/v1/ai/description`.
- Global buyer assistant widget backed by `POST /api/v1/ai/chat`.
- **Gemini adapter** (`GEMINI_API_KEY`) with deterministic local fallback when no key is configured; no key is exposed to the browser.
- Exact, tested assistant system instruction:
  1. Only suggest products from the real catalog — no invented products/prices/sellers.
  2. State exact prices in **Tomans** using configured `TOMAN_RATE_EUR/USD/JPY`.
  3. Mention discount percentages explicitly.
  4. Honestly report out-of-stock (`stock_quantity <= 0`) and limited stock.
  5. Answer concisely in Persian.

**Phase 4 — Security & SEO**
- Security review: ownership checks, role enforcement, rate limits, secret isolation, audit records.
- Router-driven document title + meta description (Vue equivalent of Next.js Metadata).
- schema.org **Product JSON-LD** on detail pages with price, currency, images, seller brand, and honest availability.

### 4.3 Documentation and process

- `docs/SRS.md`, `docs/ARCHITECTURE.md`, `docs/ROADMAP.md`.
- `docs/features/F-###/{SPEC,PLAN}.md` for every feature.
- `docs/features/F-026-srs-analysis/SRS_ANALYSIS.md` — capabilities by role and five dashboard improvements.
- `docs/features/F-027-user-journeys/USER_JOURNEYS.md` — detailed buyer/seller/admin journeys.
- `docs/adr/` — architecture decision records.
- `docs/templates/` — reusable SPEC/PLAN/ADR templates.
- `Task-List.md` — feature intake, status, priority, dependencies, change log.

---

## 5. API overview

All endpoints are under `/api/v1` (OpenAPI at `/docs`).

| Area | Endpoints |
|---|---|
| Auth | `POST /auth/register`, `POST /auth/login`, `GET /users/me` |
| Sellers | `POST /sellers/me`, `GET /sellers/me`, `PUT /sellers/me`, `GET /sellers/{slug}` |
| Products (seller) | `POST /products`, `GET /sellers/me/products`, `GET /products/{id}`, `PUT /products/{id}`, `DELETE /products/{id}` |
| Catalog (public) | `GET /catalog/products`, `GET /catalog/products/{id}` |
| Admin | `GET /admin/users`, `/admin/sellers`, `/admin/products`, `POST /admin/sellers/{id}/approve`, `/reject`, `GET/POST /admin/coupons`, `POST /admin/coupons/{id}/deactivate` |
| Cart | `POST /cart/apply-coupon` |
| AI | `POST /ai/chat`, `POST /ai/description` |
| Health | `GET /health` |

Money fields use decimal strings plus explicit currency codes; archived products and pending/rejected sellers are excluded from the public catalog.

---

## 6. Project structure

```
/
├── AGENTS.md                  # mandatory engineering rules
├── README.md
├── Task-List.md               # feature intake & delivery control
├── backend/
│   ├── app/
│   │   ├── api/v1/            # auth, sellers, products, catalog, cart, admin, ai
│   │   ├── core/              # config, error envelope
│   │   ├── infrastructure/    # SQLAlchemy models, database
│   │   └── modules/           # identity, sellers, catalog, orders, coupons, admin, ai
│   ├── migrations/versions/   # Alembic revisions 0001…0007
│   ├── scripts/seed_admin.py  # one-time admin bootstrap
│   └── tests/                 # pytest unit / integration / contract
├── frontend/
│   ├── src/
│   │   ├── components/        # layout + ui (skeletons, toast, assistant)
│   │   ├── core/              # errors, seo
│   │   ├── modules/           # auth, catalog, sellers, cart, dashboard, admin, ai
│   │   ├── router/            # routes + guards + SEO metadata
│   │   ├── stores/            # auth, theme, toast, cart
│   │   └── styles/main.css    # RTL theme, dark mode, shimmer, animations
│   ├── e2e/                   # Playwright buyer / seller / admin journeys
│   ├── tests/                 # Vitest component tests
│   └── playwright.config.ts   # channel: 'msedge'
└── docs/                      # SRS, architecture, roadmap, features, ADRs
```

---

## 7. Local setup

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install fastapi pydantic sqlalchemy alembic pyjwt argon2-cffi httpx pytest
python -m alembic upgrade head   # run after every pull; coupon APIs 500 without 0007
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

Open `http://127.0.0.1:5173`. The frontend API client is hardcoded to `http://127.0.0.1:8000/api/v1`.

### Optional environment variables

```powershell
$env:GEMINI_API_KEY = "your-key"        # enables Gemini; otherwise local fallback
$env:GEMINI_MODEL = "gemini-2.0-flash"
$env:TOMAN_RATE_EUR = "60000"
$env:TOMAN_RATE_USD = "55000"
$env:TOMAN_RATE_JPY = "400"
$env:DATABASE_URL = "sqlite:///./marketplace.db"
```

Create the first administrator from an already-registered email:

```powershell
cd backend
$env:ADMIN_EMAIL = "admin@example.com"
python -m scripts.seed_admin

# Designated Super Admin (password is never stored in source control)
$env:SUPER_ADMIN_PASSWORD = "your-strong-password"
python -m scripts.seed_super_admin
# Creates/promotes zariemahdiyeh@gmail.com with buyer + admin roles.
```

---

## 8. Testing

```powershell
# Backend (pytest)
cd backend
python -m pytest

# Frontend unit/component (Vitest)
cd frontend
npm test

# Type check + production build
npm run build

# E2E (backend + frontend must be running; uses system Microsoft Edge)
npx playwright install --with-deps   # optional: system Edge is used instead
npm run test:e2e
```

Latest verified results:

- Backend: **197 passed**
- Frontend: **90 passed** across 21 files
- Playwright: **4 journey specs** (buyer, seller, admin, coupons)
- Build: clean

---

## 9. Known limitations / future work

- The cart is a client-side store (`localStorage`) with coupon apply (`F-032`); a persisted backend cart, comparison, checkout, orders, payments, shipping, and payouts remain planned (`F-008`, `F-009`, `F-024`+).
- PostgreSQL concurrency/oversell verification is still required before production; local verification uses SQLite and Alembic migrations.
- Seller approval is implemented; broader moderation, settings, announcements, and CSV export remain planned.
- AI responses are bounded and rate-limited, but production cost monitoring and prompt-abuse tuning are still recommended.
- No legal compliance claim is made without a formal review.

---

## 10. Why this project stands out

1. **Complete role model** — buyer, seller, and admin with real backend authorization and dashboards.
2. **Commerce correctness** — exact money arithmetic, snapshots, soft deletion, stock constraints, audit records.
3. **Advanced UX** — Persian RTL interface, dark mode, skeletons, toasts, responsive grids, AI assistance.
4. **AI with safety** — server-side key isolation, catalog-grounded prompt rules, deterministic fallback, Toman price policy.
5. **Engineering discipline** — SPEC/PLAN/ADR gates, TDD evidence at every layer, 287 automated tests (197 backend + 90 frontend) plus 4 E2E journeys, documented migrations and rollback notes.
