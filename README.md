# FF ADVANCE SENCI PRO
Built from the original 11-file source package: Flask + Python sensitivity engine + SQLite + responsive HTML/CSS/JS, with an offline Android WebView package.

## Web app
`pip install -r requirements.txt && python app.py` then open http://127.0.0.1:5000.

## Engine
Calculates bounded starting values from user-entered model, RAM, DPI, screen size, touch Hz, target FPS, performance tier, play style and finger layout. Calibration uses overshoot, undershoot, tracking and stability feedback. It is an explainable deterministic model, not trained AI or game telemetry. It does not access/modify Free Fire and cannot guarantee headshots.

## Android
Offline WebView APK uses the matching client-side calculation and stores profiles on the device. Flask website profiles are stored separately in SQLite. GitHub Actions -> Build APK -> Run workflow; download artifact FF-Advance-Senci-Pro-APK.

## Tests
`python -m unittest discover -s tests -v`

Rebuild branch: original source-based clean project layout.
