# CLAUDE.md

Guidance for AI assistants working in this repository.

Start with `docs/HANDOFF.md` (goals, data model, open decisions, Volunteers site integration),
then `docs/README.md` (index of designs and ADRs), the decisions in `docs/adr/`,
the designs in `docs/design/`, and finally `README.md`.

Rules:
- Les and Jeff jointly approve architecture changes (ADR-008): a change to an ADR is a new ADR in a PR.
- Code, comments and docs in English.
- No real data in the repo, ever: fictional names on `example.org` only (see `docs/PRIVACY.md`).
- Every write goes through the app's `services.py` and records an INSERT-only audit event (ADR-007).
- Other apps read through `selectors.py`. An app never imports another app's models (ADR-009).
- No hard deletes.
- Small PRs to a branch; `main` is protected. Before a PR: `pytest` and `ruff check . && ruff format --check .`
