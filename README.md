# NOS ERP — funding center prototype

A local-first nonprofit ERP with a CRM experience, built for the
Dollar Scholars Foundation **Nonprofit Operating System (NOS)**.
Version 0.1 covers the first capability: a **funding registry** that follows
each opportunity from first idea to signed award.

> **The code is public. The data is not.** Records live only on your computer,
> in a folder outside this repository. Nothing in this repo contains real
> contacts, grants or notes. See [docs/PRIVACY.md](docs/PRIVACY.md).

Project page: https://lespam.github.io/nos-erp/ (fictional screenshots only).
Documentation and architecture decisions: [docs/README.md](docs/README.md). Handoff: [docs/HANDOFF.md](docs/HANDOFF.md).

## What it does

| Screen | Purpose |
|---|---|
| Pipeline | Board by stage (prospect → applying → submitted), deadlines that need attention, totals |
| Opportunity | Details, stage changes with history, activities, tasks, award when won |
| Leads | Capture ideas and referrals; qualify into an opportunity or close with a reason |
| Funders & contacts | One list for organizations and people |
| Tasks | Work items linked to funders, opportunities or projects |
| Data & backups | Excel export/import in the funding team's tracker layout, zip backup/restore, audit log |

Rules enforced in the service layer:

- Lost or dropped needs a reason; won needs the awarded amount and creates a `GrantAward`.
  The requested amount is never overwritten.
- Every write goes through `services.py` and writes an insert-only `audit_event`
  with no personal values (ADR-007).
- Nothing is hard-deleted.

## Run it on your computer

Requirements: Python 3.11+.

**Windows:** double-click `run-local.bat`.
**macOS/Linux:** `./run-local.sh`.

The script creates a virtual environment, installs two packages (Django, openpyxl),
prepares the database in `~/NOS-data` (Windows: `%USERPROFILE%\NOS-data`), asks you
to set a password the first time, and opens http://127.0.0.1:8000.

Try it with fictional data:

```bash
python manage.py migrate
python manage.py first_run          # creates your user; starts with an empty database
python manage.py runserver
```

## Moving data between computers

```bash
python manage.py backup                     # writes NOS-data/backups/nos-backup-<date>.zip
python manage.py restore <file.zip> --fresh # replaces the local database (old one kept as .bak)
python manage.py export_tracker out.xlsx    # Excel in the grants tracker layout
python manage.py import_tracker in.xlsx --user <username>
```

A backup zip holds `manifest.json` (format, version, counts, SHA-256) and
`data.json`. Restore rejects any other file, an unknown version or a bad checksum.

## Excel format

The export copies the funding team's "Grants tracker" sheet: sheet `Assignments`,
title in B2, headers in row 3 (`Grants`, `Status`, `Start date`, `Due on`,
`Grant Description`, `Link to External Application`), data from row 6, and the
status list `Not started / In progress / Skipped / Done`.

| ERP stage | Tracker status |
|---|---|
| prospect | Not started |
| applying | In progress |
| submitted, won, lost | Done |
| dropped | Skipped |

Import matches rows by grant name, so the same file can be imported again safely.
A won opportunity is never moved back by an import.

## Architecture

Django modular monolith (ADR-003) with these apps:

- `crm` — people, organizations, leads, activities (all personal data)
- `erp` — programs, projects, funding opportunities, stage history, awards, work items
- `audit` — insert-only audit events
- `exchange` — Excel, zip backups, local prototype pages

This prototype uses SQLite on the user's computer instead of PostgreSQL.
See [ADR-012](docs/adr/ADR-012-local-first-prototype.md) for why and for the path back.

## Development

```bash
pip install -r requirements-dev.txt
pytest
ruff check . && ruff format --check .
```

## License

MIT. See [LICENSE](LICENSE).
