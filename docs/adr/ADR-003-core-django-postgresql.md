# ADR-003: NOS core on Django + PostgreSQL

Status: Approved
Date: 2026-12-01
Owner: Les (development lead)
Related: ADR-001 (Django-native CRM), NOS brief (Phase 0)

## Context
- The NOS brief lists .NET / ASP.NET Core or Python / FastAPI as backend options.
- Existing code is Django + PostgreSQL: public site, volunteer portal and CRM design.
- The permanent technical team is 2 FTEs plus rotating volunteers.

## Decision
1. The NOS core is a **modular monolith in Django on PostgreSQL**.
2. .NET is not adopted. Two stacks would double patching, deployments and required knowledge.
3. FastAPI is added only if an isolated service justifies it, with its own ADR.
4. CiviCRM is used as a **data model reference**, not as installed software.
5. Microsoft 365 remains the identity layer (Entra ID) and collaboration layer (Graph, SharePoint, Teams). Power BI is optional (see ADR-005).

## Evaluation (Constitution, Art. XX)
- Sustainability: one stack the team already maintains.
- Knowledge: Python is shared by data scientists, economists and AI SDKs.
- Stewardship: data lives in PostgreSQL under the organization's control.

## Consequences
- Positive: existing work is kept; one deployment and one backup.
- Negative: financial modules (receipts, recurring gifts) are built in-house.
- Mitigation: clear app boundaries; every write goes through each module's service layer.
