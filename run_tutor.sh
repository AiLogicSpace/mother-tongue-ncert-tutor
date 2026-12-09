#!/usr/bin/env bash
# Mother-Tongue NCERT Tutor: start on macOS / Linux
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  echo "First run: installing packages (needs internet once)..."
  python3 -m venv .venv && .venv/bin/python -m pip install --upgrade pip \
    && .venv/bin/python -m pip install -r requirements.txt || { echo "Install failed"; exit 1; }
fi
( sleep 6; (command -v xdg-open >/dev/null && xdg-open http://localhost:8501) || open http://localhost:8501 ) >/dev/null 2>&1 &
.venv/bin/python -m streamlit run app.py
