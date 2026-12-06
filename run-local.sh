#!/usr/bin/env bash
# Start the NOS ERP on macOS/Linux. Data stays in ~/NOS-data.
set -euo pipefail
cd "$(dirname "$0")"
export NOS_DATA_DIR="${NOS_DATA_DIR:-$HOME/NOS-data}"
[ -x .venv/bin/python ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
python manage.py migrate -v0
python manage.py first_run ${NOS_SEED_DIR:+--seed "$NOS_SEED_DIR"}
python manage.py runserver 127.0.0.1:8000
