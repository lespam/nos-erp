# Privacy rules for this repository

1. **No real data in the repo.** No contacts, grants, notes, exports or backups.
   `.gitignore` blocks `*.sqlite3`, `*.zip`, `*.xlsx`, `*.csv` and `.env`, and CI fails
   if any of them is committed.
2. **Data lives outside the repo** in `NOS_DATA_DIR` (default `~/NOS-data`).
   Settings refuse a data folder inside the repository.
3. **Demo data is fictional.** `seed_demo` uses invented names on example.org.
4. **Backups and exports contain personal data.** Keep them in a private folder.
   Do not attach them to GitHub issues or pull requests.
5. **The audit log never stores personal values**, only that a field changed (ADR-007).
6. **Local prototype pages** (Projects hub, Volunteer tasks) are served from
   `NOS_DATA_DIR/demo_pages`, not from the repo, because they use internal names.
