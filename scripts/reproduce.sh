#!/bin/bash
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [ ! -x .venv/bin/python ]; then
    if [ -x /opt/homebrew/bin/python3.13 ]; then
        PYTHON=/opt/homebrew/bin/python3.13
    else
        PYTHON=python3
    fi
    "$PYTHON" -c 'import sys; assert (3,11)<=sys.version_info<(3,14), "Use Python 3.11–3.13; validated on 3.13"'
    "$PYTHON" -m venv .venv
fi
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/run_project.py
.venv/bin/python -m unittest discover -s tests -v
if [ "${RUN_SQLSERVER:-0}" = 1 ]; then
    .venv/bin/python scripts/run_sqlserver.py
fi
printf '\nListo: dashboards/commerceiq.html y notebooks/commerceiq_analysis.ipynb\n'
