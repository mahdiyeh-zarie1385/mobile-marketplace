# Detailed User Journeys — Mobile Phone Accessories Marketplace

**Sources:** `docs/SRS.md` (§4 journeys, §5 functional requirements, §6 business rules) and `docs/features/F-026-srs-analysis/SRS_ANALYSIS.md`  
**Date:** 2026-12-03  
**Status legend:** ✅ Implemented · 🔜 Planned (backend feature not built yet) · 🧪 Preview data shown in UI

---

## 0. Cross-cutting preconditions

- The UI is RTL with Persian text and Vazirmatn font (F-022/F-025).
- Authentication is a JWT access token held in memory (F-002, ADR-0005).
- All authorization is enforced server-side; route guards are UX-only (SRS NFR-SEC-001).
- Prices are decimal strings with explicit ISO 4217 currency stored as integer minor units (ADR-0004).
- Cart does not hold stock; stock is committed only in the order transaction (BR-005, FR-ORD-004).
- Required UI states: loading, empty, validation error, conflict, success, recoverable error (SRS §8.1).

| Route | Purpose | Access |
|---|---|---|
| `/register`, `/login` | Authentication | Public |
| `/dashboard` | Buyer command center | Authenticated |
| `/cart` | Client-side cart + coupon apply | Authenticated |
| `/seller/dashboard` | Seller operations | `seller` role |
| `/admin` | Admin panel | `admin` role |
| `/products`, `/products/:id` | Public catalog/search/detail | Public |
| `/sellers/:slug` | Public storefront | Public |
| `/sellers/me/edit` | Seller profile edit | `seller` role |
| `/seller/products`, `/seller/products/new`, `/seller/products/:id/edit` | Product CRUD | `seller` role |
| `/profile` | Account profile | Authenticated |

---

## 1. Buyer journey — discover, compare, cart, checkout, track

**Goal (SRS §2.1):** find a compatible accessory, compare options, buy confidently, and track the order.  
**Primary path:** Register → Login → Browse → Search → Compare → Cart → Checkout → Track.

| # | Actor action | System response | UI touchpoint | SRS FR | Status |
|---|---|---|---|---|---|
| 1 | Visitor opens `/register`, enters email + password + confirmation. | Frontend validates length/match. Backend creates account with `buyer` role and Argon2id hash. Success → auto-login (F-023) → redirect by role. | Register form, Persian labels, success alert | FR-IAM-001, FR-BUY-001 | ✅ |
| 2 | User opens `/login`, enters credentials. | Backend verifies; unknown email and wrong password return identical 401 `AUTH_INVALID_CREDENTIALS`. JWT issued; `/users/me` loads roles; redirect to role dashboard. | Login form, generic error alert | FR-IAM-003, FR-IAM-007 | ✅ |
| 3 | Buyer lands on `/dashboard`. | Welcome card, 4 stat cards (active orders, cart items, comparisons, favorites), quick actions to catalog/compare/orders. Mock values carry “پیش نمایش”. | Buyer dashboard | FR-BUY-006/007/009/013/019 | ✅ (stats 🧪) |
| 4 | Buyer opens `/products`. | Public catalog lists active products from **published** seller profiles only; default newest-first, paginated. | Product grid, search bar, filters | FR-BUY-001/002/005 | ✅ |
| 5 | Buyer searches by keyword or compatible phone model. | Backend applies case-insensitive literal substring match on title/description with escaped `%`/`_`; filters by category and currency-scoped price range. | Search input, filter controls | FR-BUY-003/004 | ✅ (model filter 🔜) |
| 6 | Buyer opens `/products/:id`. | Canonical product detail: title, description, price+currency, stock status, category, images, seller shop name. | Product detail page | FR-BUY-005 | ✅ |
| 7 | Buyer visits `/sellers/:slug`. | Public storefront shows seller name, bio, contact info, and product placeholder/grid. | Seller storefront | FR-BUY-001 | ✅ |
| 8 | Buyer compares 2–4 products. | Comparison uses canonical catalog values (price, compatibility, seller, stock), never client-cached state. | Comparison view | FR-BUY-009/010 | 🔜 F-008 |
| 9 | Buyer adds an in-stock variant to the cart with a quantity. | Displayed stock is advisory; cart stores intent only and does not reserve inventory. | Cart page | FR-BUY-006/007, BR-005 | 🔜 F-009 |
| 10 | Buyer reviews cart totals. | Line totals, fees, grand total shown with explicit currency codes. Mixed-currency carts are rejected or normalized by policy. | Cart summary | FR-BUY-008, FR-ORD-013 | 🔜 F-009 |
| 11 | Buyer enters a coupon code in `/cart` and clicks Apply. | `POST /api/v1/cart/apply-coupon` validates the code (active, unexpired) and returns the discounted total computed in integer minor units. One code per cart; no stacking. Invalid/expired codes show a stable error (`COUPON_NOT_FOUND` / `COUPON_INVALID`). | Coupon input, success/discounted total, error alert | FR-BUY-008, F-032 | ✅ (client-side cart) |
| 12 | Buyer signs in (if guest checkout is disabled) and opens checkout. | Backend confirms auth state and shipping address; guest checkout depends on open product decision SRS §13.1. | Checkout form | FR-BUY-011, FR-IAM-002 | 🔜 F-024 |
| 13 | Buyer reviews final order summary. | Shows product/variant snapshots, quantities, unit prices, seller display name, fees, total, policy version. | Order summary | FR-BUY-011, BR-010 | 🔜 F-024 |
| 14 | Buyer confirms with a stable idempotency key. | Transaction revalidates price, stock, seller state; decrements stock atomically; creates order + outbox event. Duplicate retry returns original result. | Confirm button, success page | FR-BUY-012, FR-ORD-003/004/005/006 | 🔜 F-024 |
| 15 | Buyer receives confirmation email. | Notification goes through outbox after commit; failure never rolls back the order. | Email + order detail | FR-BUY-017, FR-NTF-002/004 | 🔜 F-014/F-024 |
| 16 | Buyer opens order history/detail. | Only own orders; status and immutable snapshots visible. | `/dashboard` → orders link / order detail | FR-BUY-013/014, BR-002 | 🔜 F-011 + F-024 |
| 17 | Buyer cancels or requests a return within policy. | Backend validates eligibility, records transition + reason, restores stock if applicable, notifies. | Order detail actions | FR-BUY-015/016 | 🔜 F-013 |

```mermaid
flowchart TD
    A["ثبت نام / ورود"] --> B["داشبورد خریدار"]
    B --> C["کاتالوگ عمومی /products"]
    C --> D["جستجو و فیلترها"]
    D --> E["جزئیات محصول /products/:id"]
    E --> F["مقایسه محصولات - F-008"]
    E --> G["افزودن به سبد خرید - F-009"]
    G --> H["بررسی جمع، هزینه و ارز"]
    H --> CPN["اعمال کد تخفیف - F-032"]
    CPN -->|"کد نامعتبر یا منقضی"| CPNERR["خطای کوپن و اصلاح کد"]
    CPNERR --> CPN
    CPN -->|"کد معتبر"| I["تسویه و ایجاد سفارش - F-024"]
    I --> J["تایید ایمیل و پیگیری سفارش - F-011 / F-014"]
    J --> K["لغو یا مرجوعی - F-013"]
    I -->|"کمبود موجودی یا تغییر قیمت"| L["پاسخ ۴۰۹ و بهروزرسانی اطلاعات"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef planned fill:#fff7ed,stroke:#f59e0b,color:#7c2d12;
    class A,B,C,D,E,CPN,CPNERR done;
    class F,G,H,I,J,K,L planned;
```

### 1.1 Alternative paths
- **Guest checkout enabled:** skip step 2; account claim after order (SRS §13.1 unresolved).
- **Favorites/reviews enabled:** save product/seller or submit verified review after delivery (FR-BUY-019/020).
- **Price changes between cart and checkout:** show authoritative price and require explicit reconfirmation (SRS §4.1).
- **Stock drops before submit:** return stable 409 conflict, refresh displayed stock, preserve cart.
- **Coupon already applied:** applying again replaces the previous result; codes never stack (F-032).

### 1.2 Failure paths
- Invalid field → 422 `VALIDATION_ERROR`, safe inputs preserved.
- Unknown email / wrong password → identical generic 401; no enumeration.
- Expired/tampered JWT → 401 `AUTH_INVALID_TOKEN`; frontend clears UI auth state.
- Network loss after submit → retry with same idempotency key; no duplicate order.
- Notification failure → order remains committed; notification retried via outbox.
- Seller suspended after listing → new listings hidden; existing orders follow admin-approved policy.
- Unknown coupon → 404 `COUPON_NOT_FOUND`; inactive/expired coupon → 400 `COUPON_INVALID`; empty or mixed-currency cart → 422 `VALIDATION_ERROR`.

### 1.3 Buyer acceptance criteria
1. A buyer can register, log in, and land on `/dashboard`.
2. A buyer can browse/search/filter the public catalog and open canonical product detail.
3. Archived products and products of pending/rejected sellers never appear.
4. Checkout is idempotent and never oversells (once F-024 ships).
5. Buyer cannot read another buyer's cart/order (BR-002).
6. A valid coupon shows the discounted total; invalid/expired codes show a clear error (F-032).

---

## 2. Seller journey — onboard, publish, manage inventory, fulfill orders

**Goal (SRS §2.2):** trustworthy storefront, simple listing/stock management, clear incoming orders, reliable fulfillment.  
**Primary path:** Register → Create Profile → Await Approval → Add Product → Manage Inventory → View Orders → Fulfill.

| # | Actor action | System response | UI touchpoint | SRS FR | Status |
|---|---|---|---|---|---|
| 1 | User registers with `buyer` role, then signs in. | Account created; JWT issued. | `/register`, `/login` | FR-IAM-001/003 | ✅ |
| 2 | User opens `/sellers/me/edit` and creates a seller profile (name, shop_name, bio, structured contact_info). | Backend creates profile with `status = pending` and atomically grants the `seller` role. Slug derived from shop_name with collision suffix. | Seller profile form | FR-SEL-001/002/003, D-3 (F-010) | ✅ |
| 3 | Seller is redirected to `/seller/dashboard`. | Dashboard shows shop info, product stats, low-stock indicator, fulfillment panel (preview count), and quick actions. | Seller dashboard | FR-SEL-017 | ✅ (counts 🧪/real) |
| 4 | Seller waits for admin approval. | Public storefront and products are hidden while `pending`; approval sets `published`, rejection sets `rejected`. | Admin Sellers tab | FR-SEL-011, FR-ADM-003, BR-003 | ✅ |
| 5 | Seller opens `/seller/products/new` and adds a product. | Backend validates title, description, price (decimal string → minor units + currency), non-negative stock, category, ≤8 image URLs; product owned by seller profile. | Product form | FR-SEL-004/005/007/008/010 | ✅ |
| 6 | Seller previews/publishes the storefront. | Only active products of published sellers appear in public catalog. | `/sellers/:slug`, `/products` | FR-SEL-011, BR-003 | ✅ |
| 7 | Seller edits product price/stock via `/seller/products/:id/edit`. | Ownership enforced; archived products are not addressable (404). Existing order snapshots are never rewritten. | Product form/list | FR-SEL-004/008/011, BR-011 | ✅ |
| 8 | Seller monitors low stock. | Dashboard low-stock card counts active products with stock ≤5; threshold configuration + email alerts planned. | Seller dashboard | FR-SEL-009, FR-NTF-003 | ✅ real count / 🔜 alerts |
| 9 | Seller views incoming orders. | Order list/detail with permitted buyer info and status; requires order backend. | Seller dashboard → orders | FR-SEL-012/013 | 🔜 F-012/F-024 |
| 10 | Seller advances an order (processing → shipped → delivered). | Domain policy validates transition, writes audit entry, notifies buyer. Tracking/carrier optional. | Order detail | FR-SEL-014/015, BR-015 | 🔜 F-012 |
| 11 | Seller cancels/refunds subject to policy. | Reason required, audit recorded, stock restored if applicable. | Order detail | FR-SEL-016 | 🔜 F-013 |
| 12 | Seller reviews order and inventory summaries. | Dashboard stats + fulfillment panel provide the summary; richer analytics planned. | Seller dashboard | FR-SEL-017 | ✅ partial |

```mermaid
flowchart TD
    A["ثبت نام و ورود"] --> B["ایجاد پروفایل فروشنده - وضعیت pending"]
    B --> C{"تایید توسط ادمین؟"}
    C -->|"خیر - rejected"| D["نمایش دلیل و ویرایش مجدد"]
    D --> B
    C -->|"بله - published"| E["داشبورد فروشنده"]
    E --> F["افزودن محصول /seller/products/new"]
    F --> G["ویرایش محصول و قیمت / موجودی"]
    G --> H["پیش نمایش فروشگاه /sellers/:slug"]
    H --> I["پایش موجودی کم"]
    I --> J["مشاهده سفارشات ورودی - F-012 / F-024"]
    J --> K["پیشبرد وضعیت سفارش - F-012"]
    K --> L["لغو یا بازگشت وجه - F-013"]

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef planned fill:#fff7ed,stroke:#f59e0b,color:#7c2d12;
    class A,B,C,D,E,F,G,H,I done;
    class J,K,L planned;
```

### 2.1 Alternative paths
- Profile rejected → show reason and allow resubmission (SRS §4.2).
- Duplicate slug/SKU or invalid listing → explain conflict and prevent save.
- Seller suspended → listings hidden, existing orders follow admin-approved handling.
- Catalog import/export, multi-warehouse, promotions → later releases (FR-SEL-018/019/020).

### 2.2 Failure paths
- Buyer/seller without a seller profile calling seller endpoints → 403 `PRODUCT_FORBIDDEN`.
- Other seller's product id → 403/404 without exposing the resource.
- Reducing stock below active-order commitments → rejected or audited resolution (BR-012).
- Image URL validation failure → 422 `VALIDATION_ERROR`.

### 2.3 Seller acceptance criteria
1. Creating a profile grants `seller` role and sets `pending`.
2. Seller sees only own products; public catalog excludes pending/rejected sellers.
3. Dashboard low-stock card reflects real product stock.
4. Archiving a product makes it unaddressable (404).
5. Order fulfillment transitions are validated and audited (once F-012 ships).

---

## 3. Administrator journey — govern users, sellers, products, orders

**Goal (SRS §2.3):** operate the marketplace safely, approve sellers, moderate listings, manage configuration, resolve support cases, monitor activity.  
**Primary path:** Login → View Stats → Approve Sellers → Manage Users → Inspect Products/Orders → Audit.

| # | Actor action | System response | UI touchpoint | SRS FR | Status |
|---|---|---|---|---|---|
| 1 | Administrator signs in. | JWT contains `admin` role; post-login redirect helper sends admin to `/admin`. Route guard requires `requiresAuth` + `requiresAdmin`; non-admins are redirected to `/dashboard`. | `/login` → `/admin` | FR-ADM-001, FR-IAM-007 | ✅ |
| 2 | Admin views the operational dashboard. | Stat strip: total users/products, pending sellers, orders; overview panel: FR-ADM-011 metrics (registrations, orders, cancellations, notification failures) marked “پیش نمایش” where no endpoint exists. | `/admin` overview | FR-ADM-011 | ✅ (metrics 🧪) |
| 3 | Admin opens the attention panel. | Pending-seller count, “تایید فروشنده” shortcut to Sellers tab, audit-trail note (FR-ADM-004). | Attention panel | FR-ADM-003/004 | ✅ |
| 4 | Admin reviews seller applications in the Sellers table. | Search/paginate sellers; approve → `published`, reject with reason → `rejected`. Each state change writes exactly one audit entry with actor/action/target/reason. | Sellers tab, approve/reject buttons | FR-ADM-003/004 | ✅ |
| 5 | Admin manages users. | Users tab lists email, roles, status; no password hashes. Pagination + search UI. Activate/suspend/deactivate planned. | Users tab | FR-ADM-002, BR-015 | ✅ read / 🔜 actions |
| 6 | Admin inspects products across all sellers. | Products tab lists title, price+currency, stock, status; moderation/report actions planned. | Products tab | FR-ADM-008 | ✅ read / 🔜 moderate |
| 7 | Admin manages coupon codes in the کوپنها tab. | Creates a normalized code (trim + uppercase) with 1–100% discount and ISO expiry; lists all codes; deactivates without deleting history. Create/deactivate write exactly one audit entry each. Buyers receive 403. | Coupons tab, create form, deactivate button | FR-ADM-008, F-032 | ✅ |
| 8 | Admin inspects orders for support. | Orders tab currently shows a placeholder; order backend not implemented. | Orders tab | FR-ADM-009 | 🔜 F-024 |
| 9 | Admin reviews audit history. | AuditLog data model exists; admin UI viewer planned. | Audit note in overview | FR-ADM-004 | 🔜 UI |
| 10 | Admin configures platform settings/taxonomy/announcements. | Not yet exposed in the admin UI. | Settings tab (future) | FR-ADM-006/007/013 | 🔜 F-015 |
| 11 | Admin exports filtered reports CSV. | Not yet implemented. | Export button (future) | FR-ADM-012 | 🔜 F-018 |
| 12 | Admin attempts a privileged action beyond permission. | Denied server-side (403) and logged; UI does not decide authorization. | Error envelope | FR-ADM-001, NFR-SEC-001 | ✅ API / 🔜 UI polish |
| 13 | Admin signs out. | Navbar logout clears token in memory and returns to `/login`. | Navbar logout | FR-IAM-003 | ✅ |

```mermaid
flowchart TD
    A["ورود ادمین"] --> B["داشبورد /admin و شاخصهای عملیاتی"]
    B --> C["پنل نیاز به اقدام - فروشندگان منتظر تایید"]
    C --> D["تب فروشندگان"]
    D --> E{"تصمیم درباره فروشنده"}
    E -->|"تایید"| F["وضعیت published و ثبت AuditLog"]
    E -->|"رد با دلیل"| G["وضعیت rejected و ثبت AuditLog"]
    B --> H["تب کاربران - جستجو و صفحهبندی"]
    B --> I["تب محصولات - نظارت بر لیستها"]
    B --> CPN["تب کوپنها - ایجاد / غیرفعال کردن - F-032"]
    CPN --> CPN2["ثبت AuditLog برای ایجاد و غیرفعالسازی"]
    B --> J["تب سفارشات - F-024"]
    B --> K["تنظیمات، انواع و گزارشها - F-015 / F-018"]
    F --> L["خروج از حساب"]
    G --> L
    H --> L
    I --> L
    CPN2 --> L
    J --> L
    K --> L

    classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d;
    classDef planned fill:#fff7ed,stroke:#f59e0b,color:#7c2d12;
    class A,B,C,D,E,F,G,H,I,CPN,CPN2,L done;
    class J,K planned;
```

### 3.1 Alternative paths
- Idempotent approve/reject: repeating the same state change creates no duplicate audit entry.
- Reject without reason → 422 `VALIDATION_ERROR`.
- Non-admin navigating directly to `/admin` → redirected to `/dashboard`.
- Destructive action affecting orders/audit records requires confirmation and prefers archival (FR-ADM-014).
- Deactivating a coupon keeps it in the list with status `غیرفعال`; it cannot be re-used by buyers (F-032).

### 3.2 Failure paths
- Anonymous admin API call → 401 `AUTH_INVALID_TOKEN`.
- Buyer/seller admin API call → 403 `ADMIN_FORBIDDEN`.
- Unknown seller id → 404 `ADMIN_NOT_FOUND`.
- Duplicate coupon code or out-of-range percentage → 422 `VALIDATION_ERROR`.
- Stale admin JWT still works because roles are read from persisted user on every request (ADR-0006).

### 3.3 Admin acceptance criteria
1. Only users with `admin` role can access `/admin` and `/api/v1/admin/*`.
2. Admin can approve/reject sellers with audit entries.
3. Admin can list users without password hashes and products across sellers.
4. Overview shows operational metrics; unavailable ones are labeled preview.
5. Admin can create, list, and deactivate coupon codes; buyers get 403 (F-032).
6. Audit history UI, settings, moderation, and CSV export are tracked follow-ups.

---

## 4. Cross-role state model

| State | Buyer | Seller | Admin |
|---|---|---|---|
| Loading | Dashboard stats/catalog skeletons | Profile/products loading | Table loading + `admin-loading` |
| Empty | No products found, no favorites | No products yet | No users/sellers/products found |
| Validation error | Field errors preserved | Invalid price/stock/images | Reject reason required |
| Conflict | Stock/price changed before submit | Stock below active-order commitment | Duplicate state change (idempotent) |
| Success | Order placed / coupon applied | Product saved / seller approved | Seller published/rejected / coupon created |
| Retry | Recoverable network error | Recoverable API error | Table retry action |
| Coupon error | `COUPON_NOT_FOUND` / `COUPON_INVALID` shown near input | — | Duplicate coupon code → 422 |

---

## 5. Traceability summary

| SRS section | Journey reference |
|---|---|
| §4.1 Buyer journey | §1 steps 1–17 |
| §4.2 Seller onboard/publish | §2 steps 1–8 |
| §4.3 Seller fulfill order | §2 steps 9–12 |
| §4.4 Administrator journey | §3 steps 1–13 |
| §5.2 FR-BUY-* | Buyer table |
| §5.3 FR-SEL-* | Seller table |
| §5.4 FR-ADM-* | Admin table |
| §8.1 UI states | §4 cross-role state model |
| F-026 SRS analysis | Improvement mapping in each journey's dashboard step |
| F-032 coupon codes | §1 step 11 (buyer apply), §3 step 7 (admin manage) |
