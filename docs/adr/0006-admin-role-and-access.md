# ADR-0006: Admin Role and Privileged Access

- **Status:** Accepted
- **Date:** 2026-11-28
- **Decision owners:** product owner / AI agent

## Context

The marketplace needs privileged operations (admin listings, seller approval, future moderation). Public registration currently grants only `buyer`, and seller profiles are published immediately. A secure bootstrap path for the first administrator is required.

## Decision

- Add `admin` as a reserved role value in the existing JSON roles column; never expose a public endpoint that grants it.
- Provision the first administrator through a one-time, operator-run bootstrap script using an `ADMIN_EMAIL` environment value.
- Enforce admin access through a backend dependency that reads persisted roles on every request; JWT claims alone are not trusted for authorization.
- Audit every privileged state transition in an `audit_logs` table.

## Alternatives considered

- **Admin-promotion endpoint:** rejected; requires an existing admin and creates a bootstrapping loop.
- **Hardcoded admin email at registration:** rejected; secrets in source and accidental privilege escalation.
- **Trusting the `admin` claim in the JWT without a DB check:** rejected; stale tokens could retain or miss privileges.

## Consequences

- Existing JWTs work after promotion because roles are read from the database per request.
- A seed script/migration must be run deliberately; documented in operations.
- New seller profiles start `pending` and become publicly visible only after administrator approval; existing published profiles remain published.
- Requires audit retention and review procedures before production.

## References

- F-002 authentication, ADR-0005 token strategy
- F-003 seller profile
- `docs/features/F-010-admin-panel/SPEC.md`
