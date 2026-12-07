# ADR-007: Single audit model

Status: Approved
Date: 2026-12-01
Owner: Les (development lead)
Related: ADR-004 (separate databases), ADR-006 (roles)

## Decision
1. Each database (`crm`, `volunteers`, main) has an `audit_event` table with the **same structure**.
2. Every module writes through one function: `audit.record(...)`.
3. Django's PostgreSQL user has **INSERT only** on `audit_event`. No UPDATE or DELETE.

## Structure
| Field | Content | Example |
|---|---|---|
| actor | person or agent | `user:42`, `agent:finance` |
| on_behalf_of | person an agent acts for | `user:42` |
| action | action | `contribution.refund`, `role.grant` |
| target | affected record | `crm.Contribution#881` |
| changes | changes without personal data | `status: completed → refunded` |
| request_id | request ID | UUID |
| at | timestamp | UTC |

## Rules
- **No personal data:** for personal fields (email, name, phone, address) only the fact that they changed is logged, not the value.
- Amounts, statuses and codes are logged.
- Reads of financial data and CSV exports are also logged.

## Migration
- `AuditEvent` (volunteers) and `AccessLog` (CRM) move to this model.
- `django-reversion` stays only to restore versions; it is not the audit log.

## Retention
- Financial records: 7 years.
- Others: per each module's retention rule.

## Evaluation (Constitution, Art. XX)
- Transparency and stewardship: every human or AI action is traceable.
- Privacy (Art. XXIV): the log exposes no personal data.
