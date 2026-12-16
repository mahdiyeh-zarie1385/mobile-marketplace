# Database Design — تک‌نوا (TechNava Marketplace)

> **Implementation Note:** In the current Express backend (`server/store.ts` and `src/types/marketplace.ts`), persistent data is stored as a structured JSON document store at **`data/marketplace.json`** (`DatabaseState`), cached in memory (`memoryState`) and flushed synchronously on writes (`persistDb()`). Client-side shopping cart and theme preferences are persisted in browser `localStorage` (`technava_cart_v1`, `technava_theme`).
>
> Below is the exact schema of the active data model, including keys, validation constraints enforced by `server.ts`, denormalized snapshot fields, a complete **Mermaid ERD diagram**, and the corresponding normalized relational mapping for future SQL/RBAC migration.

---

## 1. Mermaid Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    SELLERS ||--o{ PRODUCTS : "lists (sellerId)"
    ORDERS ||--|{ ORDER_ITEMS : "contains (embedded items[])"
    PRODUCTS ||--o{ ORDER_ITEMS : "ordered as (productId)"

    SELLERS {
        string id PK "e.g. seller-ava"
        string name "Store display name"
        string city "Seller city"
        number rating "1.0 - 5.0 average"
        boolean verified "Store verification flag"
        string joinedAt "ISO date string (YYYY-MM-DD)"
        number productCount "Computed at read time (listSellers)"
    }

    PRODUCTS {
        string id PK "e.g. p-101 or p-<timestamp36>"
        string slug UK "URL-friendly Persian/ASCII slug"
        string title "3..160 chars"
        string brand "Max 60 chars"
        enum category "6 ProductCategory values"
        string description "10..2000 chars"
        string_array highlights "Key bullet specs"
        string_array seoKeywords "SEO meta keywords"
        number price "Original price >= 10000 Toman"
        number discountPercent "Integer 0..90"
        number finalPrice "Computed: round(price * (1 - discount/100))"
        number stock "Integer >= 0"
        string imageUrl "Local asset path or svg:<variant>"
        string_array colors "Available variants"
        string_array compatibility "Supported devices"
        string sellerId FK "References SELLERS.id"
        string sellerName "Denormalized snapshot from SELLERS.name"
        number sellerRating "Denormalized snapshot from SELLERS.rating"
        number rating "Product rating"
        number reviewCount "Total reviews"
        enum status "approved | pending | rejected"
        string createdAt "ISO-8601 timestamp"
    }

    ORDERS {
        string id PK "e.g. ORD-1405-101"
        string buyerName "Min 2, max 80 chars"
        string buyerPhone "Min 8, max 20 chars"
        string buyerAddress "Min 8, max 300 chars"
        string postalCode "Max 20 chars (default 1111111111)"
        number totalAmount "Sum of unitPrice * quantity in Toman"
        enum status "در حال پردازش | ارسال شده | تحویل شده"
        string createdAt "ISO-8601 timestamp"
    }

    ORDER_ITEMS {
        string productId FK "References PRODUCTS.id"
        string title "Snapshot of PRODUCTS.title at checkout"
        string sellerName "Snapshot of PRODUCTS.sellerName at checkout"
        string color "Selected color/edition"
        number quantity "Integer 1..20"
        number unitPrice "Snapshot of PRODUCTS.finalPrice at checkout"
    }
```

---

## 2. Collection & Table Specifications (`data/marketplace.json`)

The root file `data/marketplace.json` matches the `DatabaseState` interface in `server/store.ts`:

```ts
interface DatabaseState {
  sellers: SellerProfile[];
  products: Product[];
  orders: Order[];
}
```

### 2.1. `sellers` (`SellerProfile`)

Stores verified marketplace vendor profiles. Seeded with 4 initial stores (`seller-ava`, `seller-novin`, `seller-techplus`, `seller-moboart`).

| Column / Field | TS / JSON Type | Key / Constraint | Description & Notes |
| :--- | :--- | :--- | :--- |
| `id` | `string` | **PK**, Required | Unique store identifier (e.g., `seller-ava`). |
| `name` | `string` | Required | Storefront name displayed on product cards and detail pages. |
| `city` | `string` | Required | City of operation (e.g., `تهران`, `اصفهان`). |
| `rating` | `number` | Required | Seller reputation score (e.g., `4.9`). |
| `verified` | `boolean` | Required | Indicates whether the seller is verified. |
| `joinedAt` | `string` | Required | ISO date (`YYYY-MM-DD`) when the seller joined. |
| `productCount` | `number?` | *Computed* | Dynamically injected by `listSellers()` via `db.products.filter(...)`; not stored on disk. |

---

### 2.2. `products` (`Product`)

Stores all mobile accessory listings (16 seeded items: 14 `approved`, 2 `pending`).

| Column / Field | TS / JSON Type | Key / Constraint | Description & Notes |
| :--- | :--- | :--- | :--- |
| `id` | `string` | **PK**, Required | Unique ID (`p-101`..`p-116` or `p-${Date.now().toString(36)}`). |
| `slug` | `string` | **Unique**, Required | Generated via `slugifyPersian(title, id)` (max 60 chars + ID suffix). |
| `title` | `string` | Required (`3..160` chars) | Sanitized product title (`<>` stripped). |
| `brand` | `string` | Required (max `60` chars) | Manufacturer brand (defaults to `'تک‌نوا'`). |
| `category` | `ProductCategory` | **Enum**, Required | One of: `'قاب و محافظ'`, `'شارژر و آداپتور'`, `'کابل و مبدل'`, `'پاوربانک'`, `'هندزفری و صدا'`, `'هولدر و پایه'`. |
| `description` | `string` | Required (`10..2000` chars) | Product description (manual or Gemini AI-generated). |
| `highlights` | `string[]` | Array (max 5 on POST) | Key technical bullet points. |
| `seoKeywords` | `string[]` | Array (max 6 on POST) | Persian SEO keywords injected into `<meta name="keywords">`. |
| `price` | `number` | Required (`>= 10000`) | Original list price in Toman (rounded integer). |
| `discountPercent` | `number` | Required (`0..90`) | Discount percentage (clamped `0..90`). |
| `finalPrice` | `number` | *Derived / Stored* | Computed via `computeFinalPrice(price, discountPercent)`. |
| `stock` | `number` | Required (`>= 0`) | Available inventory count; decremented atomically during `createOrder()`. |
| `imageUrl` | `string` | Required | Generated image path (`/src/assets/images/*.jpg`) or bespoke SVG key (`svg:<variant>`). |
| `colors` | `string[]` | Array (max 5 on POST) | Available color/edition variants (defaults to `['مشکی']`). |
| `compatibility` | `string[]` | Array (max 6 on POST) | Compatible phone/device models. |
| `sellerId` | `string` | **FK → `sellers.id`**, Required | Links listing to owning seller (falls back to `db.sellers[0]` if unmatched in `createProduct()`). |
| `sellerName` | `string` | Denormalized | Copied from `seller.name` on creation. |
| `sellerRating` | `number` | Denormalized | Copied from `seller.rating` on creation. |
| `rating` | `number` | Required | Product rating (default `4.8` for new items). |
| `reviewCount` | `number` | Required | Review count (default `1` for new items). |
| `status` | `ProductStatus` | **Enum**, Required | `'approved' \| 'pending' \| 'rejected'`. Sellers create `'pending'`; Admins can auto-approve or moderate via `PATCH`. |
| `createdAt` | `string` | Required | ISO-8601 creation timestamp. |

---

### 2.3. `orders` (`Order`) & Embedded `items` (`OrderItem[]`)

Stores buyer checkout orders. Line items are embedded directly in `Order.items` to preserve an immutable historical price/title snapshot at purchase time.

| Column / Field | TS / JSON Type | Key / Constraint | Description & Notes |
| :--- | :--- | :--- | :--- |
| `id` | `string` | **PK**, Required | Format `ORD-1405-<3-digit random>` (e.g., `ORD-1405-101`). |
| `buyerName` | `string` | Required (`2..80` chars) | Recipient full name. |
| `buyerPhone` | `string` | Required (`8..20` chars) | Recipient mobile number. |
| `buyerAddress` | `string` | Required (`8..300` chars) | Delivery street address. |
| `postalCode` | `string` | Optional (max `20` chars) | Defaults to `'1111111111'` if omitted. |
| `items` | `OrderItem[]` | **Embedded Array**, Min 1 | Line items resolved from approved, in-stock products. |
| `totalAmount` | `number` | Computed | Sum of `unitPrice * quantity` across all `items`. |
| `status` | `OrderStatus` | **Enum**, Required | `'در حال پردازش' \| 'ارسال شده' \| 'تحویل شده'`. |
| `createdAt` | `string` | Required | ISO-8601 order timestamp. |

#### Embedded `OrderItem` Structure

| Field | TS / JSON Type | Key / Constraint | Description & Notes |
| :--- | :--- | :--- | :--- |
| `productId` | `string` | **FK → `products.id`** | Must reference an existing `approved` product with sufficient `stock`. |
| `title` | `string` | Snapshot | Product title at time of order. |
| `sellerName` | `string` | Snapshot | Seller name at time of order. |
| `color` | `string` | Required | Selected variant (falls back to `product.colors[0]`). |
| `quantity` | `number` | Required (`1..20`) | Clamped integer quantity; deducted from `product.stock`. |
| `unitPrice` | `number` | Snapshot | `product.finalPrice` at time of order. |

---

## 3. Relationships & Referential Integrity Rules

1. **Seller → Products (`1 : N`):**
   - One `SellerProfile` (`sellers.id`) owns zero or more `Product` records (`products.sellerId`).
   - **Sibling Cross-Sell Query:** `getProductWithSellerProducts(id)` filters `products` where `p.sellerId === product.sellerId && p.id !== product.id && p.status === 'approved'` (limit 6) to power the *«سایر محصولات این فروشنده»* section.
2. **Order → OrderItems (`1 : N`, Embedded Composition):**
   - Each `Order` contains 1 or more `OrderItem` snapshots inside `items[]`.
3. **Product → OrderItems (`1 : N`, Soft Reference):**
   - `OrderItem.productId` references `Product.id`. Because `title`, `sellerName`, and `unitPrice` are snapshotted at checkout, historical orders remain intact even if a seller edits or deletes a product later (`DELETE /api/products/:id`).
4. **Stock Consistency (`createOrder()`):**
   - Validates availability across *all* requested line items before decrementing `product.stock` and persisting `data/marketplace.json`.

---

## 4. Client-Side Persistence (`localStorage`)

| Key | Data Structure | Owner | Purpose |
| :--- | :--- | :--- | :--- |
| `technava_cart_v1` | `CartItem[]` (`{ product, color, quantity }`) | `src/App.tsx` | Persists buyer shopping cart across page reloads. |
| `technava_theme` | `'dark' \| 'light'` | `index.html`, `src/App.tsx` | Persists Dark/Light mode without flash on reload. |

---

## 5. Recommended Schema Evolution for RBAC & Relational SQL

To enforce full authentication and server-side RBAC in a relational database (or expanded store), the following additions are recommended:

1. **`users` Table (New):** `id (PK)`, `email (UK)`, `passwordHash`, `fullName`, `role ('buyer' | 'seller' | 'admin')`, `sellerId (FK nullable → sellers.id)`, `createdAt`.
2. **`orders.buyerUserId` (New FK):** Link orders to authenticated buyer accounts (`users.id`) so buyers can only view their own order history while Admins see all orders.
3. **Normalized `order_items` Table:** Extract `Order.items[]` into a dedicated table with `id (PK)`, `orderId (FK → orders.id ON DELETE CASCADE)`, and `productId (FK → products.id ON DELETE SET NULL)`.
4. **Indexes for Query Performance:** Add indexes on `products(status, discountPercent)`, `products(sellerId, status)`, `products(category)`, and `orders(status, createdAt)`.

---

## 6. Coupons Table (F-032)

Implemented in the FastAPI/SQLAlchemy backend via Alembic revision `0007_create_coupons`.

| Column / Field | Type | Key / Constraint | Description |
| :--- | :--- | :--- | :--- |
| `id` | `string (UUID)` | **PK** | Coupon identifier. |
| `code` | `string` | **UK**, indexed | Normalized (trim + uppercase), 3–32 chars of A–Z, 0–9 or `-`. |
| `discount_percentage` | `integer` | CHECK 1–100 | Percentage discount applied once per cart. |
| `is_active` | `boolean` | — | Admin can deactivate without deleting history. |
| `expiry_date` | `date` | — | Stored as ISO `YYYY-MM-DD`; creation accepts `YYYY-MM-DD`, `YYYY/MM/DD` or `MM/DD/YYYY` and normalizes. Past dates are rejected at creation (today is allowed); codes are rejected on/after expiry. |
| `created_at` | `datetime` (UTC) | — | Creation timestamp. |
| `updated_at` | `datetime` (UTC) | — | Last change timestamp. |

**Relationships and rules**

- Coupons are marketplace-wide and are not tied to a seller or product.
- Only users with the `admin` role may create, list, or deactivate coupons (`/api/v1/admin/coupons*`).
- Buyers apply a coupon through `POST /api/v1/cart/apply-coupon`; the cart itself stays client-side (`localStorage`) and does not reserve inventory.
- Discount is computed with exact integer minor units and rounded half-up; one coupon per cart, no stacking.
- Coupon creation and deactivation are written to `audit_logs` with actor, action, target, and reason.

**Buyer E2E note:** the shopping cart is a client-side store in the Vue 3 frontend; persisted carts and checkout remain separate future work (F-009/F-024 in the FastAPI project).