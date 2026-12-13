# ADR-0008: Orders Schema and Buyer Ownership

- **Status:** Accepted
- **Date:** 2026-12-13
- **Decision owners:** product owner / AI agent

## Context

`DATABASE-DESIGN.md` §5 recommends adding `users.fullName`, `users.sellerId`, `orders.buyerUserId`, and a normalized `order_items` table with snapshot fields. The current FastAPI/SQLAlchemy project already has `users` and `seller_profiles`, but no orders domain.

## Decision

- Extend `users` with `full_name` and nullable `seller_id` FK; keep the existing `roles` JSON column (supports multiple roles) as the relational equivalent of the documented single `role`.
- Add `orders` with `buyer_user_id` FK → `users.id`, buyer contact snapshots, integer `total_amount` in Toman (IRR is zero-decimal), Persian status enum, and `created_at`.
- Add `order_items` with `order_id` FK (CASCADE) and nullable `product_id` FK (SET NULL), plus immutable `title`, `seller_name`, and `unit_price` snapshots.
- Add the recommended composite indexes.
- No order API, checkout, stock decrement, or idempotency is implemented in this step; those belong to F-024.

## Alternatives considered

- Embedding order items as JSON (as in the Express JSON store): rejected; we use a relational schema with proper FKs.
- Storing money as float Toman: rejected; ADR-0004 requires exact integer amounts.
- Hard-deleting products referenced by orders: rejected; SET NULL preserves history.

## Consequences

- New Alembic revision required; rollback must drop order tables before removing user columns.
- Order history can be scoped by `buyer_user_id`, while admins see all orders.
- PostgreSQL verification of FKs/indexes remains a release gate.
