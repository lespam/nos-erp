# Volunteer task discovery ("swipe")

Status: prototype; rules proposed by Les, not yet confirmed. Needs Jeff's input (see HANDOFF.md, section 8.4).

Goal: a mobile-first screen that shows one open task at a time, so a volunteer can find work in seconds.

## Rules (proposed)

1. **Swipe right = interested.** A signed-in volunteer takes the task now. A visitor is asked to join,
   or to comment on the task's public GitHub issue.
2. **Swipe left = skip.** The task can appear again for that person after 30 days.
3. **Stale claims reopen.** A taken task with no activity for 7 days reopens automatically. The volunteer
   gets a warning from day 5.
4. **Everything is logged.** Every take, release and reopen writes an audit event (ADR-007).
5. **Public text only.** Cards show `public_description`, never internal notes, contacts, funders or amounts.
6. **Credits need evidence.** For code, a merged PR linked to the done task. Reviewers are designated
   coordinators (Les, Jeff), with a verifier bot for their own claims.

## Model changes on `erp.WorkItem`

| Field | Purpose |
|---|---|
| `is_open_to_volunteers` | Task can appear in discovery |
| `public_description` | The only text shown to volunteers and on GitHub |
| `internal_notes` | Staff-only notes; never shown or exported |
| `claimed_by` | Volunteer record that took the task |
| `claimed_at` | When it was taken |
| `last_activity_at` | Drives the 5-day warning and 7-day reopen |

A per-volunteer `TaskSkip` (volunteer, work item, skipped_at) supports rule 2.

## Services and selectors

- `erp.selectors.open_tasks_for(volunteer)`: open, unclaimed, not skipped in the last 30 days, public fields only.
- `erp.services.claim_task`, `release_task`, `skip_task`, `reopen_stale_claims` (scheduled daily).
- The Volunteers site calls these; it never queries `WorkItem` directly (ADR-009).
