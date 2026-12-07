# ADR-010: Security baseline

Status: Approved
Date: 2026-12-01
Owner: Les (development lead)
Related: ADR-004, ADR-007, ADR-008; Constitution Art. XIV (Digital Resilience), Art. XXIV (Privacy)

## Decision 1: tested backups (highest priority)
- Nightly encrypted backup of all three databases (`crm`, `volunteers`, main).
- Copied **off the server** to Azure Blob Storage with soft delete / immutability, so an attacker on the VM cannot delete them.
- Retention: 30 daily, 12 monthly.
- **Quarterly test restore**, recorded. A backup without a tested restore does not count.

## Decision 2: secrets
- No secrets in the repository. GitHub secret scanning with push protection is enabled.
- On the server, a `.env` file readable only by the app user.
- Azure Key Vault is adopted when there is more than one server.

## Decision 3: server hardening
- Automatic OS security patches.
- SSH with keys only, no passwords. Firewall open only on 80 and 443.
- Monthly update window for Django and PostgreSQL. Dependabot runs weekly.

## Decision 4: data breach response
A written runbook with four steps: **contain, rotate secrets, assess exposed data, notify** affected people as required by law. Les and Jeff are responsible. Every step is recorded in the audit log (ADR-007).

## Evaluation (Constitution, Art. XX)
- Sustainability: low-cost controls a two-person team can operate.
- Stewardship: data survives errors, attacks and staff turnover.
