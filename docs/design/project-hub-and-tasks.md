# Project hub and tasks: Teams, SharePoint and GitHub without duplicate data

Status: approved by Les (2026-12-06); needs Jeff's approval through ADR-016.

Recommendation: the project hub lives inside NOS as the single home for projects and tasks.
Teams carries conversation and alerts, SharePoint holds files, GitHub holds code and public issues.
Do not buy Asana now.

## One home per piece of information

Each piece of information is written in one place. Other tools keep only a link or an ID (ADR-005).

| Information | Home (writes it) | What other tools keep |
|---|---|---|
| People and organizations | NOS `crm.Contact` | `contact_id` only |
| Projects, deliverables, tasks, milestones | NOS `erp.WorkItem` | Teams: a link card. GitHub: a public issue for items marked public |
| Comments and @mentions on a task | NOS, on the WorkItem | Teams: a notification with a link back |
| Team conversation, meetings, chat | Teams | NOS: a pinned thread link, if someone adds it |
| Files (proposals, receipts, reports) | SharePoint | NOS: Graph `driveItem` ID + name; preview fetched live |
| Code, pull requests, public issues | GitHub | NOS: `GitHubLink` (repo, number, state, merged date) |
| Volunteer hours and contribution credits | NOS `volunteers` schema | GitHub: the merged PR used as evidence |
| Funding opportunities and awards | NOS `erp.FundingOpportunity` / `GrantAward` | Tasks link to them by ID |

Rule for every integration: a tool that shows NOS data shows a read-only card with a link back. Edits happen in NOS.

## What travels where

| Direction | What travels | Never travels |
|---|---|---|
| NOS → Teams | Adaptive Card alert with a link to the task | Internal notes, contact details, amounts |
| Teams → NOS | Nothing automatic; a person may pin a thread link | Chat messages |
| NOS ↔ SharePoint | File IDs; preview fetched with the viewer's own access | File copies |
| NOS → GitHub | Public issue for items marked public (`public_description` only) | Goals, internal notes, contacts |
| GitHub → NOS | Issue and PR state, merged date, author login | Nothing private exists there |

## One task table

| Table | Holds | Example |
|---|---|---|
| `erp.WorkItem` | Every task, deliverable, project step and milestone | "Send Q1 report to Funder X", due 2027-01-15 |
| `crm.Activity` | Only interactions with a contact: call, meeting, email, note | "Call with Funder X program officer" |

Rules:
1. `WorkItem` has optional links to a contact and a funding opportunity (by ID through services; no cross-app model imports, ADR-009).
2. The "next step" button on an Activity creates a `WorkItem` linked to the same contact.
3. Contact and opportunity pages list their WorkItems through a selector.
4. Volunteer task discovery (see `volunteer-task-discovery.md`) reads and writes this same table.

## Asana

Asana would become a second home for tasks, comments and contact names. Duplicate data, not price,
is the main problem. Revisit only if one of these happens:
1. The NOS task module is not in daily use by 2027-03-31.
2. More than 5 staff need cross-project workload or portfolio views.
3. A funder pays for Asana and requires it.

If Asana is adopted later, it becomes the only home for tasks and NOS reads from it in one direction.

## Integration details

**Teams.** Each project stores one Teams channel ID; the project page is pinned there as a website tab.
NOS posts Adaptive Cards through a **Workflows webhook** (classic Office 365 connector webhooks are retired).
Cards are read-only and link back to the task.

**SharePoint.** NOS creates a folder per project through Microsoft Graph and stores its ID. Attaching a
file stores only the `driveItem` ID and name. Quick preview uses Graph `driveItem: preview`; SharePoint
still checks the viewer's own access.

**GitHub.** A GitHub App sends webhooks to NOS, which updates `GitHubLink`. Only WorkItems marked
`publish_to_github` create a public issue, and only `public_description` travels; `internal_notes`
never leaves NOS. A merged PR linked to a done WorkItem is the evidence for a volunteer credit claim.
People link their own `github_login` in the portal.

## Build plan (about 7 weeks part-time, $0 in new licenses)

1. Decide: approve ADR-016.
2. Core hub: `WorkItem` fields, list and board views, links to contacts and opportunities, comments, email alerts.
3. Files: SharePoint folder per project and quick preview.
4. Teams: channel per project, website tab, Adaptive Card alerts.
5. GitHub: App webhook, public issues for marked items, merged PR as credit evidence.

## Open questions

- Does the Microsoft 365 tenant allow Workflows webhooks and a custom Teams app? Who is the tenant admin?
- One Teams channel per project, or one per foundation program?
- Which GitHub organization and repositories hold volunteer work?
