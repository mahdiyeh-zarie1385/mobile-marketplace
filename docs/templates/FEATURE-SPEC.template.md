# Feature Specification — [FEATURE-ID] [Feature Name]

- Status: Draft / Review / Approved
- Owner:
- Related backlog item:
- Related ADRs:

## 1. Problem and objective
What user problem is being solved and why? State which marketplace actors are affected (buyer, seller, administrator).

## 2. Actors and permissions
Who uses this feature? What can each actor do? What is explicitly forbidden? Include ownership rules (for example, sellers may edit only their own listings).

## 3. User journeys
Describe the primary journey, alternative paths, and failure paths, including price/stock conflict and retry paths where relevant.

## 4. Scope
### In scope
### Out of scope

## 5. Functional requirements
Use unique IDs (for example `FR-...`) and testable "shall" statements.

## 6. Business rules and invariants
Include inventory rules, money calculations, order state transitions, snapshot requirements, and consistency requirements.

## 7. UX/API behavior
Pages, states, endpoints, request/response behavior, validation, errors, pagination, and displayed stock/currency rules.

## 8. Data impact
Entities, fields, constraints, indexes, retention, migration, backfill, and deletion behavior. Note effects on existing orders and snapshots.

## 9. Security and privacy
Authentication, authorization, ownership, abuse controls, sensitive data, upload validation, and audit requirements.

## 10. Edge cases
List boundary conditions, retries, concurrent stock updates, stale prices, idempotency replay, and external failures.

## 11. Acceptance criteria
Use Given/When/Then or an equivalent objectively verifiable format.

## 12. Test strategy
Unit, integration, API/contract, E2E, security, PostgreSQL-specific and concurrency tests.

## 13. Dependencies and open questions
List blockers and decisions required before implementation.

## 14. Definition of Ready
Confirm Task-List entry, approved SPEC/PLAN, testable criteria, and ADR review.
