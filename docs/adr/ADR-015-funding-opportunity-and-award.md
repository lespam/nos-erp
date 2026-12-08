# ADR-015: One funding opportunity record and a grant award on win (amends ADR-011)

Status: Proposed (approved by Les 2026-12-05; needs Jeff, ADR-008)
Date: 2026-12-08
Owner: Les (development lead)
Amends: ADR-011. Related: ADR-013

## Context
ADR-011 defined `erp.Grant` as the signed agreement. The pipeline before signing (prospect, applying,
submitted, lost) had no home, and won/lost history and win rates by program were not possible.

## Decision
1. `erp.FundingOpportunity` is one record from prospect to won, lost or dropped, linked to a funder
   (`crm.Contact`) and a foundation program from the start.
2. `erp.StageChange` logs every stage move (who, when, reason).
3. Lost or dropped needs a reason. Won needs the awarded amount.
4. `erp.Grant` is renamed `erp.GrantAward`. It is created only from a won opportunity (one-to-one).
   Its fields are unchanged; the requested amount on the opportunity is never overwritten.
5. `GrantAllocation` points to `GrantAward`. The other ADR-011 rules stay.

## Consequences
- Positive: one query gives win and loss rates by program; full audit of the pipeline.
- Already built in `nos-erp` v0.1.
