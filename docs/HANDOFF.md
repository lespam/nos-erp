# NOS handoff: funding registry, tasks and volunteer integration

Prepared: 2026-12-07 · From: Les (development lead) · For: Jeff (executive director) and the Claude that Jeff works with
Repository: https://github.com/lespam/nos-erp (code only, public)
Frozen copy for Jeff: branch `jeff-handoff` (clone or import it into your own repository)

This document is written so that an AI assistant can read it and help Jeff
review the project and plan the integration with the Volunteers site.
It contains **no donor, grant or personal data**. Real data stays on the
pilot user's computer and is never committed.

---

## 1. Goal in one paragraph

Dollar Scholars runs on spreadsheets today. The **Nonprofit Operating System (NOS)**
is one Django system with role-based views ("centers": Funding, Programs,
Finance, Leadership, Volunteers) over one database. The first capability is a
**funding registry** that follows every funding opportunity from idea to signed
award, so no grant deadline is missed. The ask on the table is a **90-day pilot**
of that registry, starting from the funding team's existing Google Sheet,
at $0 new cost, with a review every 2 weeks and a go/stop decision at day 90.

## 2. What exists today

| Item | State | Where |
|---|---|---|
| ERP/CRM prototype v0.1 (`nos-erp`) | Working, local-first, CI green | `github.com/lespam/nos-erp` |
| Project page with fictional screenshots | Published | https://lespam.github.io/nos-erp/ |
| Architecture decisions ADR-003 to ADR-011 | Approved by Les | `docs/adr/` (added with this handoff) |
| ADR-012 to ADR-016 | Proposed | `docs/adr/` |
| Volunteer task discovery ("swipe") | Rules and model: `docs/design/volunteer-task-discovery.md`; HTML mock shared by Les | |
| Projects hub and tasks design | `docs/design/project-hub-and-tasks.md`; HTML mock not included (internal names) | |
| Pitch deck with live demos | Shared separately by Les | not in this package |

### Stack of `nos-erp`
- Python 3.11+, Django 5.2, openpyxl. SQLite for the pilot (ADR-012); PostgreSQL in production (ADR-003).
- Apps: `crm` (people, organizations, leads, activities), `erp` (programs, projects,
  funding opportunities, stage history, awards, work items), `audit`
  (insert-only events), `exchange` (Excel import/export in the team's tracker layout, zip backup/restore).
- All writes go through each app's `services.py`; each write records an `audit_event`.
- Tests: `pytest`. Lint: `ruff check . && ruff format --check .`
- Run with fictional data: `python manage.py migrate && python manage.py seed_demo && python manage.py runserver` (user `demo` / password `demo`).

## 3. Architecture decisions (summary)

Full text in `docs/adr/`. Les and Jeff are the Technical Governance Board for year one (ADR-008):
every new or changed ADR needs both approvals on a pull request.

| ADR | Decision |
|---|---|
| 003 | Modular monolith in **Django + PostgreSQL**. No .NET. CiviCRM is a data model reference, not installed software. Microsoft 365 = identity (Entra ID) and collaboration (SharePoint, Teams). |
| 004 | CRM data (contacts, contributions) isolated from other modules; others reference people by `contact_id`. No hard deletes (`is_deleted`, `merged_into`). **Amendment pending, see section 7.** |
| 005 | One owner per entity; only the owner writes it. Files live in SharePoint (store the Graph ID). Reporting in Python over read-only `reporting` views; Power BI optional. |
| 006 | **Entra ID authenticates, Django authorizes.** Staff roles from Entra groups synced at sign-in; volunteers sign in as **B2B guests** and get the Volunteer group. Link users by Entra `oid`, never by email. |
| 007 | One `audit_event` table per database, same structure, **INSERT-only**, never stores personal values (only that a field changed). Supports AI agents (`actor` + `on_behalf_of`). Financial retention 7 years. |
| 008 | Les + Jeff approve every ADR via PR until 2027-12-01. 7-day response window. |
| 009 | One repo; every app has `models/services/selectors/api/tests/README`. **An app never imports another app's models**; it calls the other app's services or selectors. Protected `main`, PR + review + CI. Code and docs in English. |
| 010 | Nightly encrypted off-server backups (Azure Blob, immutable), quarterly tested restore, no secrets in repo, SSH keys only, breach runbook. |
| 011 | `erp.Program` = permanent foundation program; `erp.Project` = dated work under one program; funding allocated to programs/projects. `core.Program` (class/curriculum program on the public site) is a different thing and stays unchanged. |
| 012 (proposed) | The pilot runs on the user's computer with SQLite, data folder outside the repo, zip backups, Excel export in the team's sheet layout. Same schema and services as production, so moving to PostgreSQL is a settings change plus a restore. |
| 013 (proposed) | One PostgreSQL database with schemas `crm`, `erp`, `volunteers`; foreign keys across schemas; personal data only in `crm`. Amends 004. |
| 014 (proposed) | New roles `nos-fondeo` (own pipeline, no money) and `nos-analisis` (read-only reporting, no personal data). Amends 006. |
| 015 (proposed) | One `FundingOpportunity` from prospect to won/lost with `StageChange` history; `Grant` renamed `GrantAward`, created on win. Amends 011. |
| 016 (proposed) | Tasks only in `erp.WorkItem`; no Asana now; Teams = alerts, SharePoint = files, GitHub = public issues and evidence. |

## 4. Data model (as built in v0.1)

```
crm.Contact            person or organization (CiviCRM style); is_deleted, merged_into
crm.Relationship       person ↔ organization, role
crm.Lead               idea / purchased list / referral → qualified into an opportunity or closed with a reason
crm.Activity           call / meeting / email / note (planned or done); requires a Contact
erp.Program            foundation program (permanent)
erp.Project            dated project under one Program
erp.FundingOpportunity ONE record from prospect → applying → submitted → won / lost / dropped
erp.StageChange        history of every stage change (who, when, reason)
erp.GrantAward         created only when an opportunity is won (amount awarded, dates, restriction)
erp.WorkItem           THE task table (to do / in progress / done), optional links to Project, Contact, FundingOpportunity
audit.AuditEvent       insert-only log (ADR-007)
```

Rules enforced in services: lost or dropped needs a reason; won needs the awarded
amount and creates a `GrantAward`; the requested amount is never overwritten; nothing is hard-deleted.

Planned later (designed, not built): `GrantAllocation`, `GrantPayment`, `Expense`, `TimeEntry`.
Full model, rules and roles: `docs/design/data-model.md`.

## 5. Privacy rules (must survive any integration)

1. No real data in any repository: no contacts, grants, notes, exports, backups.
   CI in `nos-erp` fails on `*.sqlite3`, `*.zip`, `*.xlsx`, `*.csv`.
2. Donor and contribution data is visible only to finance roles.
3. Volunteer-facing screens show only a task's public description, never internal notes,
   funder names or amounts.
4. The audit log never stores personal values.

## 6. Prototypes

### 6.1 Volunteer task discovery ("swipe") 
Mobile-first cards, one task at a time. Proposed rules (not yet confirmed):
- Swipe right = interested: a signed-in volunteer takes the task; a visitor is asked to join, or to comment on the task's GitHub issue.
- Swipe left = skip; the task can show again after 30 days.
- A taken task with no activity for 7 days reopens automatically; warning from day 5.
- Every take, release and reopen is logged in the audit log.
- Volunteer credits require evidence (for code: a merged PR); reviewers are designated coordinators (Les, Jeff).

### 6.2 Projects hub
One page per project with its tasks, files and conversation links. Design rules:
- **Tasks live only in NOS (`erp.WorkItem`).**
- Teams = conversation + alerts (Adaptive Cards through a Workflows webhook; classic Office 365 connectors are retired).
- SharePoint = files (store the driveItem ID, preview through Graph).
- GitHub = public issues and PRs as evidence of volunteer work.

### 6.3 Funding center (the `nos-erp` app)
Pipeline board, opportunity page with stage history, leads, funders and contacts, tasks,
data page (Excel export/import, backup/restore, audit log). See the repo README.

## 7. Open decisions (need Jeff)

| # | Decision | Les's position | Document |
|---|---|---|---|
| 1 | Approve the 90-day pilot of the funding registry | Yes | Board vote planned before 2027-01-08 |
| 2 | Tasks live only in `erp.WorkItem`; do not buy Asana now | Approved by Les | ADR-016 |
| 3 | One PostgreSQL database with schemas `crm`, `erp`, `volunteers` | Approved by Les | ADR-013 (amends 004) |
| 4 | Funding and analysis roles | Approved by Les | ADR-014 (amends 006) |
| 5 | One funding opportunity record; `Grant` becomes `GrantAward` | Approved by Les | ADR-015 (amends 011) |
| 6 | Local-first SQLite pilot | Proposed | ADR-012 |
| 7 | Volunteer task discovery rules | Proposed | `design/volunteer-task-discovery.md` |

Under ADR-008, Jeff approves an ADR by approving its pull request.
Full designs: `docs/design/` (index in `docs/README.md`).

## 8. Integration with the Volunteers site

### 8.1 Assumptions (please confirm)
- A1. "The Volunteers site" is the **volunteer portal inside the organization's existing Django website**
  (separate repo, Django, deployed to Azure on push to `main`, Jeff approves PRs). Earlier notes say it has
  `core` and `volunteers` apps, a `core.Program` class-program model, its own `AuditEvent`, and
  volunteer/participant and GitHub-link records. **These details are from notes, not verified in code**;
  Jeff's Claude should read that repo before planning.
- A2. That site uses SQLite today; ADR-003 targets PostgreSQL.
- A3. Les's decision (2026-12-04): the CRM/ERP becomes apps **inside the site's Django project**,
  not a separate service. `nos-erp` is the incubator for those apps.

### 8.2 Recommended approach
Move the `nos-erp` apps into the site's Django project **one app at a time**, behind
the ADR-009 boundary rules, instead of connecting two systems through an API.
Reason: one deployment, one login, one backup (ADR-003), and the apps were built with
the same structure for this purpose. A REST API between two deployments is the fallback
only if the site cannot take new apps.

Suggested order:
1. `audit` first: adopt the shared `audit_event` structure; migrate the volunteer `AuditEvent` to it (ADR-007).
2. `erp.WorkItem` + volunteer task discovery (the swipe) — the most visible win for volunteers.
3. `crm` + the funding center, restricted to staff roles.
4. `exchange` (backup/Excel) only while the pilot still needs it.

### 8.3 Integration points

| Point | What connects | Proposed rule |
|---|---|---|
| **Identity** | One Django user model for staff and volunteers | Entra SSO; staff roles from Entra groups; volunteers as B2B guests (ADR-006). `nos-erp` uses the default `auth.User` today, so it adopts whatever user model the site has. |
| **Volunteer task discovery** | Site's volunteer pages ↔ `erp.WorkItem` | Add to WorkItem: `is_open_to_volunteers`, `public_description`, `claimed_by` (volunteer record), `claimed_at`, `last_activity_at`. Volunteer pages read through `erp.selectors` (only open, public fields) and write through `erp.services` (claim, release, reopen). A scheduled command reopens stale claims. |
| **Volunteer ↔ person record** | Volunteer profile ↔ `crm.Contact` | Link by `contact_id`, no cross-schema foreign key (ADR-004). Volunteer hours and profile stay owned by the volunteers app (ADR-005). |
| **GitHub evidence and credits** | Existing GitHub-link records ↔ WorkItem | A WorkItem can carry a GitHub issue URL; a merged PR is the evidence for a credit claim. |
| **Programs** | `core.Program` (class) vs `erp.Program` (foundation) | Keep both; label them "class program" and "foundation program" (ADR-011). |
| **Audit** | Volunteer `AuditEvent` ↔ `audit.AuditEvent` | One structure, INSERT-only, no personal values (ADR-007). |
| **Alerts** | Task claimed / reopened → Teams | Optional Teams Workflows webhook; no data beyond task title and link. |

### 8.4 Questions for Jeff
1. Is "the Volunteers site" the volunteer portal in the existing website repo, or a different site? What is it built on?
2. Can Les's Claude get read access to that repository to verify models and routes?
3. Database today: SQLite or PostgreSQL? Is a move to PostgreSQL on Azure acceptable during 2027-Q1?
4. How do volunteers sign in today (Entra B2B guests, Django accounts, other)?
5. Which volunteer records exist (profile, hours, roles, GitHub links, credits)? Who owns them?
6. Do you prefer the "apps inside the site" approach (recommended) or a separate service with an API?
7. Should open tasks be visible to anonymous visitors (with a "join" call to action), or only to signed-in volunteers?
8. Who reviews volunteer credit claims besides Les and you?
9. Are you OK with decisions 2–7 in section 7, or do you want to discuss any of them first?

## 9. Rules for an AI assistant working on this

- Read the ADRs before proposing structure; a change to an ADR needs a new ADR PR approved by Les and Jeff.
- Code, comments and repo docs in **English**.
- Never put real names of donors, funders, grants, contacts or volunteers in code, tests, fixtures, issues or PRs. Use fictional data on `example.org`.
- Every write goes through `services.py` and records an audit event; reads for other apps go through `selectors.py`.
- No hard deletes. No cross-app model imports.
- Small PRs to a branch; never push to `main`.
