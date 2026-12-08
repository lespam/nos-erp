# NOS data model v1 (funding to dollars spent)

Status: approved by Les (2026-12-04/05); needs Jeff's approval through ADR-013, ADR-014 and ADR-015.
Built so far in `nos-erp` v0.1: everything in the `crm` schema and, in `erp`, `Program`, `Project`,
`FundingOpportunity`, `StageChange`, `GrantAward` and `WorkItem`. The money tables are designed, not built.

## Decisions

1. **One opportunity record.** `erp.FundingOpportunity` covers the whole pipeline, NetSuite style.
   Every stage move is logged in `StageChange`. Winning adds a `GrantAward` with the final amount,
   so the requested amount is never overwritten. Lost and dropped records stay with their reason,
   so win and loss rates by program come from one query.
2. **One PostgreSQL database, separate schemas** `crm`, `erp`, `volunteers`, with real foreign keys
   between them (ADR-013). Personal data (emails, phones, conversation notes) stays in `crm`.
   The reporting user has no access to `crm`.
3. **Leads are separate from opportunities.** Ideas, referrals and purchased lists go into `crm.Lead`.
   A lead is qualified into an opportunity or closed with a reason; it is never deleted.
4. **The CRM is an experience, not a system.** Role-based centers (Funding, Programs, Finance,
   Leadership, Volunteers) show different screens over the same data.
5. **One `Contact` table** for people and organizations (CiviCRM pattern). Roles such as funder or
   vendor come from the records that point to the contact, not from a contact type.
6. **Tasks live only in `erp.WorkItem`** (ADR-016). `crm.Activity` holds only calls, meetings,
   emails and notes.

## Flow

```mermaid
flowchart LR
  L[crm.Lead] -- qualify --> O[erp.FundingOpportunity]
  O -- every stage move --> S[erp.StageChange]
  O -- won --> A[erp.GrantAward]
  A --> GA[erp.GrantAllocation] --> P[erp.Program / erp.Project]
  A --> GP[erp.GrantPayment]
  A --> E[erp.Expense]
  T[erp.TimeEntry] -- hours x approved rate --> E
  O -. funder .-> C[crm.Contact]
  W[erp.WorkItem] -.-> O
  W -.-> C
  W -.-> P
```

## Schema `crm` (all personal data)

Nothing is hard-deleted: records are marked `is_deleted` or `merged_into`.

| Entity | Purpose | Key fields |
|---|---|---|
| `Contact` | One row per person or organization | `contact_type`, `first_name`, `last_name`, `organization_name`, `organization_type`, `email`, `phone`, `website`, `notes`, `is_deleted`, `merged_into` |
| `Relationship` | A person's role at an organization | `person`, `organization`, `role`, `is_active` |
| `Lead` | Not yet real work: ideas, referrals, purchased lists | `source`, `source_list`, `license_terms`, `target_contact` or `target_name`, `description`, `owner`, `status` (open → qualified / dropped / expired), `review_by`, `close_reason`, `opportunity` |
| `Activity` | Calls, meetings, emails, notes (past or planned) | `activity_type`, `subject`, `details`, `status`, `date`, `owner`, `contact` (required), `lead` or `opportunity` |

Rules:
- A lead past its `review_by` date shows on a "needs a decision" list until someone extends, qualifies or closes it.
- Qualifying a lead creates the opportunity and, if needed, the contact. Duplicates are checked then.
- Marking an activity done offers a "next step", saved as a new `WorkItem` linked to the same contact.

## Schema `erp` (pipeline and money; no emails, phones or notes)

| Entity | Purpose | Key fields | Built |
|---|---|---|---|
| `FundingOpportunity` | One record from prospect to won or lost | `funder` → Contact, `program`, `opportunity_type`, `title`, `amount_requested`, `currency`, `deadline`, `link`, `stage`, `owner`, `close_reason` | Yes |
| `StageChange` | History of every stage move | `opportunity`, `from_stage`, `to_stage`, `changed_by`, `changed_at`, `reason` | Yes |
| `GrantAward` | Signed agreement, created only when won | `opportunity` (1:1), `amount_awarded`, `currency`, dates, `restriction`, `reporting_obligations` | Yes |
| `Program` | Permanent foundation program (ADR-011) | `name`, `is_active` | Yes |
| `Project` | Dated work inside one program | `program`, `name`, dates, `status` | Yes |
| `WorkItem` | Every task | `title`, `status`, `due_date`, `owner`, optional `project`, `contact`, `funding_opportunity` | Yes |
| `GrantAllocation` | Share of an award per program or project | `award`, `program` or `project`, `amount` | No |
| `GrantPayment` | Money received (receivable) | `award`, `amount`, `received_on`, `reference` | No |
| `Expense` | Money spent (payable) | `vendor` → Contact, `award`, `project`, `category`, `amount`, `date`, `status`, `paid_on`, `receipt_file` (SharePoint Graph ID) | No |
| `TimeEntry` | Hours per project | `person`, `project`, `date`, `hours`, `rate` (from the approved compensation policy) | No |

Rules:
- Lost or dropped needs a reason; won needs the awarded amount.
- Allocations cannot exceed `amount_awarded`.
- An expense charged to an award cannot exceed its available balance (received minus spent).
- Personnel cost = approved hours × approved rate, recorded as an `Expense` of category personnel.
  Payroll itself runs in an external payroll service.

## Roles and access

See ADR-006 and the proposed ADR-014. One person can hold several roles.

| Role (Entra group) | Leads, opportunities, activities | Money | Reports |
|---|---|---|---|
| Leadership (`nos-admin`) | See and edit all; reassign; close | See all | All |
| Funding (`nos-fondeo`, proposed) | Create leads; edit own; see unassigned | None | Own numbers |
| Analysis (`nos-analisis`, proposed) | Counts only | Totals only | Read-only `reporting` views, no personal data |
| Coordination (`nos-coordinacion`) | None | Record expenses and hours | Own projects |
| Finance (`nos-finanzas`) | None | Record payments; pay expenses | Financial |

A Marketing role is deferred until a newsletter or campaigns module exists.

## Out of scope for v1 (can be added without reworking the model)

| Item | How it could be solved later | Rough effort |
|---|---|---|
| Addresses, several emails per contact, tags | `Address`, `Email`, `Tag` tables in `crm` | 1 week |
| Communication consent | `Consent` per channel with date and source; required before a Marketing role | 1 week |
| Outlook sync for activities | Microsoft Graph on a shared mailbox, or a BCC address | 2–3 weeks |
| Donor receipts and contributions | `Contribution` and `Receipt` in a Finance module; PayPal webhook | 3–4 weeks |
| Invoices to funders | `Invoice` built from one award's expenses, exported as PDF | 2 weeks |
| Donor portal | Read-only pages for funders as Entra B2B guests; totals by category | 3–4 weeks |
| General ledger, Form 990 | Do not build: use nonprofit accounting software plus a monthly export | setup only |

Effort assumes one part-time developer working with an AI assistant; ±50%.

## Open questions

1. Who records expenses and payments until the team grows? Recommended: two-person rule
   (one records, the other approves and pays).
2. Board approval before anyone is paid from a grant: recommended one short board meeting that
   approves a conflict-of-interest policy, a delegation table and a compensation policy with
   rates and yearly caps; the system then enforces the approved rates.
