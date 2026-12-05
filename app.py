from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, session
import sqlite3
from datetime import datetime
import qrcode
import io
import json
import os

app = Flask(__name__)
app.secret_key = "bkad-labs-offline-kiosk-secret-key"
ADMIN_PIN = "2026"

DB_NAME = "kiosk_analytics.db"
CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "kiosk_name": "ATX LOCAL PULSE",
    "location_label": "Round Rock / ATX • Offline-First",
    "sponsor_title": "South Congress Coffee Co.",
    "sponsor_desc": "Tap below to scan & claim 15% off any iced latte next door!",
    "sponsor_url": "https://github.com",
    "wifi_string": "WIFI:T:WPA;S:ShopGuestWiFi;P:coffee123;;",
    "tracks": [
        {"title": "Your Original Single (Preview)", "file": "/static/music/track1.mp3"},
        {"title": "East Side Midnight (ATX Indie)", "file": "/static/music/track2.mp3"},
        {"title": "Barton Springs Groove (ATX Indie)", "file": "/static/music/track3.mp3"}
    ],
    "map_pins": [
        {"name": "You Are Here", "type": "you", "x": 50, "y": 50, "desc": "Current Host Cafe Location", "url": "https://google.com"},
        {"name": "15% Off Coffee", "type": "deal", "x": 72, "y": 34, "desc": "2 min walk • Show QR at register", "url": "https://google.com"},
        {"name": "Live Music Tonight", "type": "venue", "x": 28, "y": 68, "desc": "Indie Sets @ 8 PM • Scan for Directions", "url": "https://google.com"}
    ]
}

def load_config():
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "map_pins" not in data:
        data["map_pins"] = DEFAULT_CONFIG["map_pins"]
    return data

def save_config(data):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT,
            item_name TEXT,
            timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route("/")
def home():
    session.pop("unlocked", None)
    cfg = load_config()
    return render_template("index.html", cfg=cfg)

@app.route("/login", methods=["GET", "POST"])
def login():
    next_page = request.args.get("next", "/admin")
    error = False
    if request.method == "POST":
        if request.form.get("pin") == ADMIN_PIN:
            session["unlocked"] = True
            return redirect(next_page)
        error = True
    return render_template("login.html", next_page=next_page, error=error)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("unlocked"):
        return redirect(url_for("login", next="/admin"))

    cfg = load_config()
    saved = False
    if request.method == "POST":
        cfg["kiosk_name"] = request.form.get("kiosk_name", cfg["kiosk_name"])
        cfg["location_label"] = request.form.get("location_label", cfg["location_label"])
        cfg["sponsor_title"] = request.form.get("sponsor_title", cfg["sponsor_title"])
        cfg["sponsor_desc"] = request.form.get("sponsor_desc", cfg["sponsor_desc"])
        cfg["sponsor_url"] = request.form.get("sponsor_url", cfg["sponsor_url"])
        cfg["wifi_string"] = request.form.get("wifi_string", cfg["wifi_string"])
        cfg["tracks"] = [
            {"title": request.form.get("track1_title", ""), "file": "/static/music/track1.mp3"},
            {"title": request.form.get("track2_title", ""), "file": "/static/music/track2.mp3"},
            {"title": request.form.get("track3_title", ""), "file": "/static/music/track3.mp3"}
        ]
        cfg["map_pins"] = [
            {
                "name": request.form.get("pin0_name", "You Are Here"),
                "type": "you",
                "x": int(request.form.get("pin0_x", 50)),
                "y": int(request.form.get("pin0_y", 50)),
                "desc": request.form.get("pin0_desc", ""),
                "url": request.form.get("pin0_url", "")
            },
            {
                "name": request.form.get("pin1_name", "Local Deal"),
                "type": "deal",
                "x": int(request.form.get("pin1_x", 72)),
                "y": int(request.form.get("pin1_y", 34)),
                "desc": request.form.get("pin1_desc", ""),
                "url": request.form.get("pin1_url", "")
            },
            {
                "name": request.form.get("pin2_name", "Music Venue"),
                "type": "venue",
                "x": int(request.form.get("pin2_x", 28)),
                "y": int(request.form.get("pin2_y", 68)),
                "desc": request.form.get("pin2_desc", ""),
                "url": request.form.get("pin2_url", "")
            }
        ]
        save_config(cfg)
        saved = True
    return render_template("admin.html", cfg=cfg, saved=saved)

@app.route("/qr")
def make_qr():
    url = request.args.get("url", "https://github.com")
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")

@app.route("/track", methods=["POST"])
def track():
    data = request.json
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        "INSERT INTO interactions (event_type, item_name, timestamp) VALUES (?, ?, ?)",
        (data.get("event_type"), data.get("item_name"), datetime.now().isoformat())
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "logged"})

@app.route("/stats")
def stats():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT event_type, item_name, COUNT(*) FROM interactions GROUP BY event_type, item_name")
    rows = c.fetchall()
    conn.close()
    return jsonify({"summary": [{"type": r[0], "item": r[1], "count": r[2]} for r in rows]})

@app.route("/dashboard")
def dashboard():
    if not session.get("unlocked"):
        return redirect(url_for("login", next="/dashboard"))

    period = request.args.get("period", "30d")
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if period == "30d":
        c.execute("""
            SELECT event_type, item_name, COUNT(*)
            FROM interactions
            WHERE timestamp >= datetime('now', '-30 days', 'localtime')
            GROUP BY event_type, item_name
            ORDER BY COUNT(*) DESC
        """)
    else:
        c.execute("""
            SELECT event_type, item_name, COUNT(*)
            FROM interactions
            GROUP BY event_type, item_name
            ORDER BY COUNT(*) DESC
        """)
    rows = c.fetchall()
    conn.close()

    impressions = sum(r[2] for r in rows if r[0] == "camera_impression")
    ad_claims = sum(r[2] for r in rows if r[0] == "ad_claim")
    music_plays = sum(r[2] for r in rows if r[0] == "music_play")
    wifi_scans = sum(r[2] for r in rows if r[0] == "wifi_scan")
    total_taps = sum(r[2] for r in rows if r[0] != "camera_impression")
    engagement_rate = round((total_taps / impressions) * 100, 1) if impressions > 0 else 100.0

    return render_template(
        "dashboard.html",
        rows=rows,
        impressions=impressions,
        ad_claims=ad_claims,
        music_plays=music_plays,
        wifi_scans=wifi_scans,
        total_taps=total_taps,
        engagement_rate=engagement_rate,
        period=period
    )

if __name__ == "__main__":
    init_db()
    load_config()
    app.run(host="127.0.0.1", port=5000, debug=True)