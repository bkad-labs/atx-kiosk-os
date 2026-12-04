from flask import Flask, render_template, request, jsonify, send_file
import sqlite3
from datetime import datetime
import qrcode
import io

app = Flask(__name__)
DB_NAME = "kiosk_analytics.db"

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
    return render_template("index.html")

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

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)