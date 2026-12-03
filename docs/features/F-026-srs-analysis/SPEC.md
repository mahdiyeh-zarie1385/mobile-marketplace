# Feature Specification — F-026 SRS Dashboard Alignment

- Status: Approved (explicit user request)
- Owner: AI agent / product owner
- Related backlog item: `F-026`
- Related documents: `docs/SRS.md`, `SRS_ANALYSIS.md`

## 1. Objective
Analyze the SRS by role and align the Buyer, Seller, and Admin dashboards with the capabilities and operational metrics it defines.

## 2. Scope
- Produce `SRS_ANALYSIS.md` with role-based capability inventory and 5 dashboard improvements.
- Update the three dashboard components with SRS-aligned stats, quick actions, and status panels.
- Use clearly labeled mock values where the backend has no order/cart endpoint yet.
- Keep existing selectors, API calls, RTL/Persian styling, and all tests intact.

## 3. Requirements
- **FR-026-001:** Analysis shall list all FR-BUY, FR-SEL, FR-ADM requirements by role.
- **FR-026-002:** Each dashboard shall expose at least three SRS-aligned statistics.
- **FR-026-003:** Dashboards shall include quick actions/panels mapped to SRS journeys.
- **FR-026-004:** Mock data shall be labeled as preview until real endpoints exist.

## 4. Acceptance criteria
1. `SRS_ANALYSIS.md` exists and covers all role-based requirements.
2. Existing dashboard tests pass unchanged.
3. New tests confirm the added stats/panels.
4. Frontend build passes.
