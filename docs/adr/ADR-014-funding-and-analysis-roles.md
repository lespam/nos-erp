# ADR-014: Funding and analysis roles (amends ADR-006)

Status: Proposed (approved by Les 2026-12-04; needs Jeff, ADR-008)
Date: 2026-12-08
Owner: Les (development lead)
Amends: ADR-006

## Decision
Add two Entra security groups, synced to Django groups like the others.

| Entra group | Django group | Access | Change approved by | MFA |
|---|---|---|---|---|
| `nos-fondeo` | Funding | Create leads; edit own leads, opportunities and activities; see unassigned leads; no money | Les or Jeff | Recommended |
| `nos-analisis` | Analysis | Read-only `reporting` views; counts and totals; no personal data | Les or Jeff | Recommended |

Pipeline leads (`nos-admin`: Les, Jeff) see and edit everything, reassign and close.
A Marketing role is deferred until a newsletter or campaigns module exists.

## Consequences
- The first funding researcher can work alone on their own pipeline without seeing money or other people's work.
- Every role change is logged (ADR-006, ADR-007).
