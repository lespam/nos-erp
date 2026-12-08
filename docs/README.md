# Documentation

Start here: [HANDOFF.md](HANDOFF.md).

| Document | What it covers | Status |
|---|---|---|
| [HANDOFF.md](HANDOFF.md) | Goals, what exists, open decisions, Volunteers site integration, questions | Current |
| [PRIVACY.md](PRIVACY.md) | Rules that keep real data out of the repo | In force |
| [design/data-model.md](design/data-model.md) | Full data model v1: `crm`, `erp`, roles, out of scope | Approved by Les; needs Jeff |
| [design/project-hub-and-tasks.md](design/project-hub-and-tasks.md) | Tasks, Teams, SharePoint, GitHub; Asana evaluation | Approved by Les; needs Jeff |
| [design/volunteer-task-discovery.md](design/volunteer-task-discovery.md) | Swipe rules and `WorkItem` changes | Proposed |

## Architecture decisions

| ADR | Title | Status |
|---|---|---|
| [003](adr/ADR-003-core-django-postgresql.md) | Django + PostgreSQL modular monolith | Approved |
| [004](adr/ADR-004-separate-crm-database.md) | CRM keeps its own database | Approved; amended by 013 if approved |
| [005](adr/ADR-005-data-ownership-and-reporting.md) | Data ownership and Python reporting | Approved |
| [006](adr/ADR-006-identity-and-roles.md) | Identity and roles | Approved; amended by 014 if approved |
| [007](adr/ADR-007-single-audit-model.md) | Single audit model | Approved |
| [008](adr/ADR-008-technical-governance-board.md) | Private (shared directly) | Approved |
| [009](adr/ADR-009-repository-and-code-standards.md) | Repository and code standards | Approved |
| [010](adr/ADR-010-security-baseline.md) | Private (shared directly) | Approved |
| [011](adr/ADR-011-grants-programs-projects.md) | Grants, foundation programs, projects | Approved; amended by 015 if approved |
| [012](adr/ADR-012-local-first-prototype.md) | Local-first prototype for the pilot | Proposed |
| [013](adr/ADR-013-one-database-with-schemas.md) | One database with schemas | Proposed |
| [014](adr/ADR-014-funding-and-analysis-roles.md) | Funding and analysis roles | Proposed |
| [015](adr/ADR-015-funding-opportunity-and-award.md) | One funding opportunity record, award on win | Proposed |
| [016](adr/ADR-016-tasks-and-project-hub.md) | Tasks only in NOS; project hub integrations | Proposed |

"Approved" ADRs were approved by Les as development lead. Under ADR-008, Jeff's approval on a pull
request makes each one final.
