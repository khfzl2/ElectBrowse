#!/usr/bin/env python3
"""
Elect Browser — Flask + PyWebView local app

Run:
  python app.py

Optional (to package):
  pip install pyinstaller
  pyinstaller --onefile --add-data "templates:templates" --add-data "static:static" app.py
"""

import os
import json
import threading
import webbrowser
from pathlib import Path
from flask import Flask, send_from_directory, jsonify, request, abort, render_template, send_file

BASE_DIR = Path(__file__).resolve().parent
SITES_FILE = BASE_DIR / "sites.json"

def load_sites():
    if not SITES_FILE.exists():
        return []
    try:
        return json.loads(SITES_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []

def save_sites(sites):
    SITES_FILE.write_text(json.dumps(sites, indent=2), encoding="utf-8")

# Ensure file exists
if not SITES_FILE.exists():
    save_sites([])

app = Flask(__name__, static_folder="static", template_folder="templates")

# Serve main UI
@app.route("/")
def index():
    return render_template("index.html")

# API: list sites
@app.route("/api/sites", methods=["GET"])
def api_list_sites():
    sites = load_sites()
    return jsonify(sites)

# API: create or update site
@app.route("/api/sites", methods=["POST"])
def api_create_site():
    data = request.get_json()
    if not data or "domain" not in data:
        return jsonify({"error":"domain required"}), 400
    domain = data["domain"].strip().lower()
    domain = "".join(c for c in domain if c.isalnum() or c in "-")
    if domain == "":
        return jsonify({"error":"invalid domain"}), 400
    sites = load_sites()
    # replace or append
    site_obj = {
        "domain": domain,
        "description": data.get("description",""),
        "pages": data.get("pages", [])
    }
    idx = next((i for i,s in enumerate(sites) if s.get("domain")==domain), None)
    if idx is not None:
        sites[idx] = site_obj
    else:
        sites.append(site_obj)
    save_sites(sites)
    return jsonify(site_obj)

# API: get single site
@app.route("/api/sites/<domain>", methods=["GET"])
def api_get_site(domain):
    sites = load_sites()
    s = next((x for x in sites if x.get("domain")==domain), None)
    if not s:
        return jsonify({"error":"not found"}), 404
    return jsonify(s)

# API: delete site
@app.route("/api/sites/<domain>", methods=["DELETE"])
def api_delete_site(domain):
    sites = load_sites()
    new = [s for s in sites if s.get("domain")!=domain]
    save_sites(new)
    return jsonify({"ok": True})

# API: export all sites as JSON file
@app.route("/api/export", methods=["GET"])
def api_export():
    return send_file(str(SITES_FILE), as_attachment=True, download_name="elect_sites.json")

# API: import sites (replace or merge)
@app.route("/api/import", methods=["POST"])
def api_import():
    # Accept JSON body with list or file upload
    if request.is_json:
        payload = request.get_json()
    else:
        if "file" not in request.files:
            return jsonify({"error":"no json file"}), 400
        f = request.files["file"]
        try:
            payload = json.load(f)
        except Exception:
            return jsonify({"error":"invalid json file"}), 400
    if not isinstance(payload, list):
        return jsonify({"error":"expected a JSON array of sites"}), 400
    save_sites(payload)
    return jsonify({"ok": True, "count": len(payload)})

# Serve site content at /s/<domain> (renders first page or simple index of pages)
@app.route("/s/<domain>")
@app.route("/s/<domain>/<int:page_idx>")
def serve_site(domain, page_idx=0):
    sites = load_sites()
    s = next((x for x in sites if x.get("domain")==domain), None)
    if not s:
        return f"<h2>Site {domain}.ele.browser not found</h2><p>Use the app to create it.</p>", 404
    pages = s.get("pages", [])
    if page_idx < 0 or page_idx >= len(pages):
        return f"<h2>Invalid page</h2>", 404
    pg = pages[page_idx]
    # If language is html, serve content as HTML.
    if pg.get("language","html") == "html":
        return pg.get("content","")
    else:
        return f"<pre>{pg.get('content','')}</pre>"

# Static (already handled by Flask) - but expose a small health check
@app.route("/health")
def health():
    return jsonify({"status":"ok"})

def open_browser(url):
    try:
        webbrowser.open(url)
    except Exception:
        print("Open your browser and visit:", url)

def run_server(open_gui=True, host="127.0.0.1", port=5000, use_webview=True):
    url = f"http://{host}:{port}/"
    if use_webview:
        try:
            import webview
            # Run Flask in a thread, start webview window which loads the UI
            def _run_flask():
                app.run(host=host, port=port, threaded=True)
            t = threading.Thread(target=_run_flask, daemon=True)
            t.start()
            # Wait briefly for server to start
            import time; time.sleep(0.5)
            webview.create_window("Elect Browser (local)", url, width=1100, height=750)
            webview.start()
            return
        except Exception as e:
            print("pywebview not available or failed:", e)
            print("Falling back to opening a browser tab.")
    # No webview: run Flask normally and open default browser
    def _run():
        app.run(host=host, port=port)
    t = threading.Thread(target=_run, daemon=True)
    t.start()
    if open_gui:
        open_browser(url)
    try:
        # keep main thread alive to let user Ctrl+C to stop
        t.join()
    except KeyboardInterrupt:
        print("Shutting down...")

if __name__ == "__main__":
    # default: try to use webview if available
    run_server(use_webview=True)