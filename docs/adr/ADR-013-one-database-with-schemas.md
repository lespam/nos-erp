# ADR-013: One PostgreSQL database with schemas (amends ADR-004)

Status: Proposed (approved by Les 2026-12-05/06; needs Jeff, ADR-008)
Date: 2026-12-08
Owner: Les (development lead)
Amends: ADR-004. Related: ADR-005, ADR-007, ADR-012

## Context
- ADR-004 kept the CRM and the volunteer portal in separate databases, linked by `contact_id` with no foreign key.
- The same Django project connects to every database, so separate databases add little protection.
- They cost foreign keys, single-query reports, and a second backup and migration path.

## Decision
1. One PostgreSQL database with three schemas: `crm`, `erp`, `volunteers`.
2. Foreign keys may cross schemas. The nightly orphan check is no longer needed for them.
3. Personal data (emails, phones, conversation notes) lives only in `crm`.
4. The reporting user has no grant on `crm` (ADR-005).
5. The volunteer portal moves into the same database as the `volunteers` schema, inside the same Django project.

## Kept from ADR-004
- No hard deletes (`is_deleted`, `merged_into`).
- One `audit_event` per schema (ADR-007).

## Consequences
- Positive: real integrity, one backup, one migration path, simple reports.
- Negative: one database failure affects all modules.
- Mitigation: ADR-010 backups and quarterly restore tests.
