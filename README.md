```markdown
# Elect Browser — Python (Flask) local app

This is a minimal Python app that serves a small "browser" UI and a backend to create and host local "elect" sites (saved to disk). It can open as a desktop window using pywebview and can be packaged into a single executable with PyInstaller.

Files:
- app.py — Flask backend + optional pywebview launcher
- templates/index.html — frontend UI
- static/styles.css — styling
- static/app.js — frontend behavior (talks to Flask API)
- requirements.txt — Python requirements
- sites.json — created automatically to store saved sites

Quick start (single-machine):
1. Create a virtual environment (recommended):
   python -m venv venv
   source venv/bin/activate   # Linux/macOS
   venv\Scripts\activate      # Windows

2. Install dependencies:
   pip install -r requirements.txt

3. Run:
   python app.py

   - If pywebview is installed, a desktop window will open.
   - If pywebview is not installed, the app will open your default browser at http://127.0.0.1:5000/

Packaging into a single executable (optional):
1. Install PyInstaller:
   pip install pyinstaller

2. Build (example command — adjust for platform):
   pyinstaller --onefile \
     --add-data "templates:templates" \
     --add-data "static:static" \
     app.py

   On Windows, use semicolon style for --add-data:
   pyinstaller --onefile --add-data "templates;templates" --add-data "static;static" app.py

3. The built executable will be in `dist/app` (or dist/app.exe on Windows). Run it — it will start the local server and open the UI.

Notes and limitations:
- This stores sites in `sites.json` in the same folder as app.py.
- The "elect://" custom scheme is simulated inside the UI. When viewing a created site it is served at:
  http://127.0.0.1:5000/s/<domain>
  and the UI shows addresses like elect://<domain>.ele.browser for convenience.
- The frontend uses srcdoc to render saved HTML pages. Certain browser security policies may limit embedded content.
- This is intended as a local/demo app. For public sharing or real hosting you'd need a proper server and domain support.

If you want, I can:
- Add an export/import UI button (already implemented server-side) and wire the frontend to it.
- Add a simple authentication layer and store per-user sites (SQLite).
- Create a tested PyInstaller spec and a ready-to-run packaged binary for your OS.

```