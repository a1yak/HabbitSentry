#!/usr/bin/env bash
# Build HabbitSentry for Linux. Needs Python 3.12+ with tkinter (Ubuntu: sudo apt install python3-tk).
set -euo pipefail
python3 -m pip install -r requirements-build.txt
python3 validation/run_validation.py || echo "WARNING: validation reported mismatches"
python3 -m PyInstaller --noconfirm --clean --onefile --windowed --add-data "../thesis/learning_catalogue/catalogue.csv:data" --add-data "habbitsentry/d5c_model.json:habbitsentry" --name HabbitSentry main.py
echo "Done: dist/HabbitSentry"
