# ADR-009: Repository and code standards

Status: Approved
Date: 2026-12-01
Owner: Les (development lead)
Related: ADR-003, ADR-008

## Decision 1: one repository, same structure in every app
```
crm/  erp/  credits/  hr/  audit/  ...
  models.py      # data
  services.py    # the only write path
  selectors.py   # permission-aware reads (visible_to)
  api/           # DRF endpoints
  tests/
  README.md      # purpose, owner, sensitive data
```
Rule: an app never imports another app's `models`. It only calls that app's `services` or `selectors`.

## Decision 2: protected `main` branch
- No direct pushes, for anyone.
- Every change goes through a pull request with at least 1 review.
- Tests must pass in GitHub Actions before merge.

## Decision 3: automated quality
- Formatting and linting: ruff.
- Tests: pytest, with a permission test for every piece of sensitive data.
- Vulnerable dependencies: Dependabot.

## Decision 4: language
- Code, comments and all repository documentation (ADRs, READMEs, runbooks) are in **English**.
- Spanish copies are kept only for the development lead, outside the repository.

## Evaluation (Constitution, Art. XX)
- Knowledge and sustainability: any volunteer who learns one app can work in the others.
- Accessibility: one shared language for a distributed volunteer team.
