# ADR-0003: Inventory Oversell Prevention Strategy

- **Status:** Proposed — must be finalized before F-010 implementation
- **Date:** 2026-11-26

## Context

Multiple buyers may attempt to purchase the last units of the same product variant at the same time. A read-then-write check in application code is unsafe under concurrency and can lead to overselling, negative stock, and broken orders. Stock displayed in the catalog and cart is advisory and cannot be trusted as a guard.

## Decision

Use a PostgreSQL transactional strategy in the order use case:

- Authoritative stock is `stock_on_hand` per `ProductVariant`, with a database `CHECK` constraint forbidding negative values.
- Decrement stock with a conditional update, for example `UPDATE inventory_items SET stock_on_hand = stock_on_hand - :qty WHERE variant_id = :id AND stock_on_hand >= :qty`, and require exactly one affected row.
- For orders with multiple variants, lock affected inventory rows with `SELECT ... FOR UPDATE` in a deterministic order inside the same transaction to avoid deadlocks.
- Revalidate price, currency, quantities, and seller status inside the same transaction before committing.
- Use an idempotency key unique per buyer/request scope so retries return the original order and never double-decrement stock.
- Map insufficient stock to a stable HTTP 409 conflict response with no partial order.
- Commit the order, order events, and outbox notification records atomically; external calls happen only after commit.

If a product requirement or schema constraint makes this unsuitable, evaluate an alternative strategy (for example, database-level advisory locking) and prove correctness with concurrent PostgreSQL integration tests before accepting it. A short-lived stock hold, if approved, must have an explicit expiry and a separate ADR.

## Consequences

- PostgreSQL is required for authoritative concurrency tests.
- SQLite tests remain useful for portable logic but cannot validate this invariant.
- Conflict errors must be mapped to a stable HTTP 409 response.
- The exact lock ordering, active-state predicate, and any hold expiry must be specified in F-010.
- Seller stock edits must respect quantities already committed by active orders.
