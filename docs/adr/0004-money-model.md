# ADR-0004: Integer Minor Units with Explicit Currency

- **Status:** Accepted
- **Date:** 2026-11-26

## Context

The marketplace lists products for sale, calculates cart totals and order fees, supports multiple sellers and potentially multiple currencies, and must retain historical price snapshots. Binary floating-point arithmetic introduces rounding errors that corrupt totals and refunds, while implicit currencies make cross-seller orders ambiguous.

## Decision

Represent every monetary amount as an integer count of the currency's minor units together with an explicit ISO 4217 currency code (for example, `1999` + `EUR` for €19.99). Use `Decimal` only at parsing and formatting boundaries, converting to and from minor units explicitly. Never use binary floating point for money.

Cart line totals, fees, discounts, order totals, and refunds use the same representation. An order must use a single currency across all items and fees, or it is rejected. Each `OrderItem` snapshots unit price, currency, product title, variant, SKU, and seller display name so later catalog changes never rewrite history. API payloads express monetary amounts as decimal strings with an explicit currency code, never as JSON numbers.

## Consequences

- Arithmetic is exact for addition, multiplication by integer quantity, and integer-based fee calculation.
- Percentage-based discounts and refunds require an explicit documented rounding rule in the feature that introduces them.
- Every money field must carry or inherit a currency; mixed-currency carts require an explicit policy.
- Frontend formatting must not reintroduce floating-point arithmetic into calculations.
- Tests must cover zero-decimal currencies, maximum values, rounding boundaries, and mixed-currency rejection.
