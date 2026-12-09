# FF ADVANCE SENCI PRO

A data-driven Free Fire sensitivity assistant. It generates suggested settings from device characteristics and player preferences, then supports iterative calibration using user-entered aim-test results.

## Honest limitations
- The generator uses a deterministic calculation and bounded calibration algorithm; it is not random output.
- It does not read Free Fire private memory, modify game files, bypass anti-cheat, or guarantee headshots.
- Device details such as DPI and FPS must be entered by the user when the browser cannot reliably access them.
- Aim training is an independent practice module, not in-game aim assist.

## Stack
- Frontend: HTML5, CSS3, vanilla JavaScript
- Backend: Python 3 + Flask REST API
- Database: SQLite
- CI: GitHub Actions

## Run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

## API
- GET /api/health
- POST /api/generate
- POST /api/calibrate
- GET /api/profiles
- DELETE /api/profiles/<id>

This is a starter implementation. Generated values are recommendations, not measured game-engine values.