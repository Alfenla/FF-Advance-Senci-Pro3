# FF Advance Senci Pro

Responsive Flask + SQLite sensitivity configuration website, designed to run in a mobile browser and be wrapped by an Android WebView.

## Features
- User registration and login (password hashes, sessions)
- Sensitivity recommendation generator: General, Red Dot, 2x, 4x, Sniper, Free Look, Fire Button and DPI
- Gun-wise starting-point profiles for 20 weapons
- Device record database and admin device entry
- Profile save/load/delete and JSON/TXT export
- Client request form and admin order status management
- Responsive mobile-first dark esports interface
- `/health` endpoint for basic health checks

## Important accuracy note
The generated numbers are configurable starting points, not measured game-engine values. No sensitivity setting can guarantee headshots, accuracy, recoil control, or aim lock. Actual results depend on game version, device, screen, touch sampling, FPS, HUD, grip and player technique. Tune one variable at a time in the game's Training Mode. This app does not inject into or modify Free Fire.

## Run locally (Windows / macOS / Linux)
1. Install Python 3.10 or newer.
2. Extract this folder and open a terminal in it.
3. Create a virtual environment:
   - Windows: `py -m venv .venv` then `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Set a strong admin password and secret key before first run:
   - macOS/Linux: `export ADMIN_PASSWORD='your-strong-password'` and `export SECRET_KEY='a-long-random-secret'`
   - PowerShell: `$env:ADMIN_PASSWORD='your-strong-password'` and `$env:SECRET_KEY='a-long-random-secret'`
6. Start: `python app.py`
7. Open `http://127.0.0.1:5000`

Default admin username is `admin`. If `ADMIN_PASSWORD` is not set on the very first database initialization, the initial password is `ChangeMe123!`. Change it before exposing the site publicly. For an existing database, changing the environment variable does not reset the existing admin password.

## Android phone + Termux
This runs the backend locally on your phone; it is not an APK yet.
1. Install Termux from a trusted source such as F-Droid or the official Termux GitHub releases.
2. In Termux:
   ```sh
   pkg update -y && pkg upgrade -y
   pkg install python unzip -y
   ```
3. Move the ZIP into Termux storage (if needed run `termux-setup-storage`), then extract it:
   ```sh
   cd ~/storage/downloads
   unzip FF_Advance_Senci_Pro.zip
   cd FF_Advance_Senci_Pro
   ```
4. Install and run:
   ```sh
   pip install -r requirements.txt
   export ADMIN_PASSWORD='choose-a-strong-password'
   export SECRET_KEY='replace-with-a-long-random-secret'
   python app.py
   ```
5. Open `http://127.0.0.1:5000` in Chrome on the same phone. Keep Termux running while using the site.

## Android WebView wrapper
A WebView cannot directly reach a Flask server hosted on a different device unless that server is reachable over the network. For a local-on-phone prototype:
- Run Flask in Termux on `127.0.0.1:5000`.
- In your Android app, load `http://127.0.0.1:5000`.
- For a production APK, bundle/launch the backend as an Android service or deploy Flask to HTTPS hosting and point WebView to that HTTPS URL. A plain WebView wrapper alone does not package Python/Flask.
- If using Android Studio, add the INTERNET permission and enable JavaScript only for your trusted app URL. Avoid cleartext traffic in production; use HTTPS.

Minimal WebView Kotlin example:
```kotlin
val webView = findViewById<WebView>(R.id.webView)
webView.settings.javaScriptEnabled = true
webView.settings.domStorageEnabled = true
webView.webViewClient = WebViewClient()
webView.loadUrl("https://YOUR-HTTPS-HOST/")
```

## Admin
Visit `/login`, sign in as `admin`, then open `/admin`.
Create a normal account from `/register` to use the user dashboard.
Admin can add device records and update client order statuses.

## Production checklist
- Set strong `SECRET_KEY` and `ADMIN_PASSWORD`.
- Use HTTPS and a production WSGI server (e.g. Waitress or Gunicorn).
- Add CSRF protection, rate limiting, password reset, email verification and database backups before public launch.
- Do not expose Flask's development server to the public internet.
- Add ownership checks and audit logs if you expand admin features.
