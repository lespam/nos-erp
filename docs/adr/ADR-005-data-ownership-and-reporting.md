# ADR-005: Data ownership and Python reporting

Status: Approved
Date: 2026-12-01
Owner: Les (development lead)
Related: ADR-003, ADR-004

## Decision 1: one owner per entity

| Entity | Where it lives | Owner |
|---|---|---|
| People and organizations (`Contact`) | `crm` database | CRM |
| Contributions and receipts | `crm` database (finance role only) | Finance |
| Volunteer profile and hours | `volunteers` database | Coordination |
| Grants, programs, projects, assets | main database | ERP |
| Vendors | `Contact` in `crm` + procurement record in ERP | ERP |
| Documents | file in SharePoint; metadata (Graph ID) in main database | ERP |

Rules:
- Only the owner writes the entity, through its service layer.
- Other modules reference it by ID.

## Decision 2: in-house reporting with Python
- Reports are built in Python (pandas/DuckDB, Jupyter, Django pages).
- Power BI is **optional** and not part of the core.
- Each database exposes a `reporting` schema of read-only views with no sensitive data.
- Reports connect with a read-only PostgreSQL user.

## Evaluation (Constitution, Art. XX)
- Sustainability and stewardship: reports are versioned code in GitHub, with no licenses.
- Knowledge: data scientists and economists work in their usual tools.

## Consequences
- Negative: no ready-made dashboards for non-technical users at first.
- Mitigation: publish reports as pages inside the Django app, with role-based permissions.
