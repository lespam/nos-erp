# ADR-012: Local-first prototype for the funding registry pilot

Status: Proposed
Date: 2026-12-06
Owner: Les (development lead)
Related: ADR-003 (Django + PostgreSQL), ADR-004 (databases), ADR-007 (audit), ADR-010 (security)

## Context
- The 90-day pilot starts with one user (funding research) and the team's grants tracker sheet.
- The code should be public so volunteers can contribute.
- No server, credentials or hosted database are approved yet, and real data must stay private.

## Decision
1. The pilot runs **on the user's computer**: Django + **SQLite**, started with one script.
2. The database lives in `NOS_DATA_DIR` (default `~/NOS-data`), **outside the repository**.
   Settings refuse a data folder inside the repo.
3. Data moves between computers as a **backup zip** (manifest + JSON + SHA-256).
4. The **Excel export** follows the funding team's tracker layout, so nobody loses their sheet.
5. The schema, services and audit rules are the ones planned for production, so the
   code moves to PostgreSQL (ADR-003) by changing the database setting and loading a backup.

## Deviation from ADR-003
SQLite instead of PostgreSQL, and no `crm`/`erp` schemas, for the pilot only.
Separate schemas and the read-only reporting user return with the server (ADR-004 amendment).

## Consequences
- Positive: $0, no server, no accounts, data never leaves the computer.
- Negative: one user at a time; no shared live view; backups depend on the user.
- Mitigation: the Data page shows where data lives and offers a one-click backup.
  The pilot reviews (every 2 weeks) check that a recent backup exists.
