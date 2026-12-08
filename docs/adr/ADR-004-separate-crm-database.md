# ADR-004: The CRM keeps its own database

Status: Approved
Date: 2026-12-01
Owner: Les (development lead)
Confirms: ADR-002. Related: ADR-003

## Context
- The NOS brief asks for a single source of truth.
- Merging the CRM into the main database was evaluated. The decision is to keep it isolated, like the volunteer portal.

## Decision
1. The CRM (contacts, contributions, receipts, consent) lives in the `crm` database.
2. The volunteer portal keeps its own database.
3. Other modules reference a person or organization by `contact_id` (an integer), not a foreign key.

## Consequences
- Positive: donor data is isolated; backup and retention per database.
- Negative: no referential integrity or transactions across databases.
- Mitigation:
  - Services check that a `contact_id` exists before saving.
  - A nightly command reports orphaned IDs.
  - A contact is never deleted; it is marked `merged_into` or `is_deleted`, so references never break.
  - Reports read read-only views with no sensitive data (see ADR-005).
