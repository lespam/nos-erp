# ADR-006: Identity and roles

Status: Approved
Date: 2026-12-01
Owner: Les (development lead)
Related: Microsoft SSO (Oct 2026), ADR-003

## Decision
1. **Microsoft Entra ID authenticates; Django authorizes.**
2. Staff roles are assigned through **Entra security groups**. Django copies them to its groups at every sign-in.
3. Volunteers sign in as **B2B guests** and get the Volunteer group on registration.
4. Volunteer areas and tasks are managed in Django, not in Entra.
5. Users are linked by Entra `oid`, never by email. The tenant ID is used, not `common`.

| Entra group | Django group | Change approved by | MFA |
|---|---|---|---|
| `nos-admin` | Administration | Les and Jeff, both | Required |
| `nos-finanzas` | Finance (contributions, receipts) | Les and Jeff, both | Required |
| `nos-coordinacion` | Projects, volunteers, credits | Les or Jeff | Recommended |
| `nos-personal` | Contacts without financial data | Les or Jeff | Recommended |
| B2B guests | Volunteer | Automatic | One-time code |

## Audit
Every role change is logged: who made it, for whom, which group and when.

## Consequences
- Positive: disabling a Microsoft account removes all access immediately.
- Negative: a role change made in Entra applies at the next sign-in.
- Mitigation: short session lifetime for sensitive groups.
