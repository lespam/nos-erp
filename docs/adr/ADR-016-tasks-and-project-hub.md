# ADR-016: Tasks live only in NOS; project hub integrations

Status: Proposed (approved by Les 2026-12-06; needs Jeff, ADR-008)
Date: 2026-12-08
Owner: Les (development lead)
Related: ADR-005, ADR-009. Details: `docs/design/project-hub-and-tasks.md`

## Context
Two designs could each hold a task: `crm.Activity` with type task, and `erp.WorkItem`.
Buying Asana would add a third. Each extra home creates duplicate, drifting data.

## Decision
1. Every task, deliverable and milestone lives only in `erp.WorkItem`.
2. `crm.Activity` holds only interactions: call, meeting, email, note. Its "next step" creates a WorkItem.
3. Do not buy Asana now. Revisit on 2027-03-31, or earlier if a funder requires it. If adopted later,
   Asana becomes the only task home and NOS reads from it in one direction.
4. Teams = conversation and read-only alerts (Workflows webhook, Adaptive Cards).
   SharePoint = files (NOS stores the `driveItem` ID). GitHub = public issues and PRs as evidence.
5. Volunteer task discovery reads and writes `WorkItem` through `erp` services and selectors.

## Consequences
- Positive: one task list for staff and volunteers; $0 in licenses.
- Negative: NOS must build its own task views and alerts.
- Mitigation: start with list and board views and email alerts; add Teams cards next.
