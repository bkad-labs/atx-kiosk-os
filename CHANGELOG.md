## v6.1 — Air-Gapped Interactive Neighborhood Map & Pin CMS
### Feature Overview
Expanded the Kiosk UI (`index.html`) into a 3-column layout (**Neighborhood Deals + Explore Nearby Map + Featured Local Artists**) and extended the PIN-protected `/admin` panel (`admin.html` & `app.py`) to manage map pins without editing code.

### Troubleshooting & Engineering Resolutions
1. **External Map Asset Truncation (`unpkg.com` / `cdnjs`):**
   - *Issue:* Attempting to download external `leaflet.js` and `leaflet.css` files via terminal copy-paste truncated the `@1.9.4/dist/` URL path, resulting in an uninitialized blank map container.
   - *Resolution:* Eliminated third-party mapping library dependencies entirely by building a **100% self-contained HTML5/CSS percentage-coordinate map overlay** (`index.html`). Supports custom local map backgrounds (`/static/map/neighborhood.png`) with a fallback tactical grid, clickable color-coded pins (`You Are Here`, `Local Deals`, `Music Venues`), `map_pin_tap` SQLite tracking, and instant QR direction popups.
2. **Configuration Schema Recovery (`JSONDecodeError`):**
   - *Issue:* Manual edits to `config.json` introduced a syntax error (`json.decoder.JSONDecodeError: Expecting value: line 21 column 3`), preventing `load_config()` from booting the Flask server.
   - *Resolution:* Reset `config.json` to regenerate cleanly from `DEFAULT_CONFIG`, added backward-compatible key checks (`if "map_pins" not in data`) in `app.py`, and built full visual pin editing (`X/Y%` coordinates, labels, descriptions, and QR URLs) directly into `/admin` so operators never need to hand-edit JSON files.

---

## v5.1 — Touchscreen Operator PIN Security & Session Auto-Lock
### Feature Overview
Added touchscreen keypad authentication (`login.html`) protecting `/admin` and `/dashboard` behind a configurable 4-digit `ADMIN_PIN` with automatic session lock (`session.pop("unlocked", None)`) whenever the UI returns to the public kiosk home route (`/`).

---

## v5.0 — Local Content Management System (`/admin`)
### Feature Overview
Replaced hardcoded HTML sponsors and track titles with a local JSON-backed configuration engine (`config.json`), allowing operators to update kiosk branding, host guest Wi-Fi QR strings, sponsor deals, and artist track titles live from the browser.

---
## v4.0 — Visual Advertiser & Host ROI Report Dashboard (`/dashboard`)
### Feature Overview
Built a dedicated visual reporting interface (`/dashboard`) that transforms raw SQLite interaction logs into an executive-ready Proof-of-Engagement report for host venues and local business sponsors.

### Key Capabilities
- **Executive KPI Summary Cards:** Aggregates real-time totals for Camera Impressions, Total Screen Taps, QR Deals Claimed, Music Previews, Guest Wi-Fi Scans, and calculated **Tap-Through Engagement Rate (%)**.
- **Campaign & Track Breakdown Table:** Queries SQLite (`GROUP BY event_type, item_name ORDER BY COUNT(*) DESC`) and renders relative engagement progress bars so local advertisers and independent artists can see exact conversion performance at a glance.

---
## v3.0 — Privacy-First Edge-AI Foot-Traffic Counter (`people_counter.py`)
### Feature Overview
Added an offline OpenCV computer-vision background service (`people_counter.py`) that detects viewer presence via USB webcam in RAM, discards every frame immediately (zero disk writes/zero PII), and posts anonymous `camera_impression` events to the local Flask telemetry API (`/track`).

### Troubleshooting & Engineering Resolutions
1. **Python 3.15 & OpenCV 5.x API Compatibility:**
   - *Issue:* Installing default `opencv-python` on Python 3.15 pulled OpenCV `5.1.0.95`, raising `AttributeError: module 'cv2' has no attribute 'CascadeClassifier'`.
   - *Resolution:* Configured a dedicated Python 3.12 runtime environment via the Windows Python Install Manager and pinned the dependency to OpenCV 4.x (`"opencv-python<5"`), restoring stable Haar cascade detection.
2. **Windows Camera Initialization & Local Loopback Routing:**
   - *Issue:* Initial webcam capture exhibited Windows MSMF driver wake-up latency, and local `urllib` telemetry requests required explicit `localhost` loopback resolution on Windows 10.
   - *Resolution:* Verified camera initialization behavior and routed local HTTP POST requests directly to `http://localhost:5000/track` with an 8-second cooldown debounce to prevent duplicate counts while a viewer interacts with the screen.
3. **End-to-End Verification:**
   - Confirmed live `camera_impression` events logging alongside touchscreen `ad_claim`, `music_play`, and `wifi_scan` metrics in `kiosk_analytics.db` via `/stats`.

---
# Engineering & Architecture Changelog

## v2.1 — Air-Gapped Server-Side QR Generation Fix
### Problem
During testing of the Kiosk UI (`index.html`), clicking the **"Unlock QR Coupon"** and **"Guest Wi-Fi"** buttons failed to render the modal popup. Inspecting Chrome's Developer Console revealed:
```text
Uncaught ReferenceError: QRCode is not defined at openQR
```
### Root Cause Analysis
1. **External CDN Dependency:** The initial prototype relied on a third-party CDN script (`qrcode.min.js`), which conflicts with our goal of building a 100% offline-capable kiosk OS.
2. **Incomplete Local Asset Download:** Attempting to download the external `.js` asset locally via terminal resulted in a `1 KB` redirect wrapper rather than the full library, leaving `QRCode` undefined in the browser.

### Resolution (Architectural Upgrade)
Instead of relying on external client-side JavaScript libraries, QR code generation was moved entirely to the **local Python/Flask backend**:
- Installed `qrcode[pil]` and `Pillow` to generate QR images natively in Python.
- Added a dedicated `/qr` Flask endpoint (`app.py`) that dynamically generates a `PNG` QR code in memory (`io.BytesIO`) and serves it directly to the UI with zero disk writes.
- Updated `openQR()` in `templates/index.html` to load `<img src="/qr?url=...">` natively.

### Impact
- **100% Air-Gapped Reliability:** Zero external internet calls or third-party JavaScript CDNs required at runtime.
- **Cleaner Frontend:** Removed external `<script>` dependencies and simplified client-side DOM rendering.

---

## v2.0 — Local Audio Preview & Interactive QR Modals
- Added local HTML5 audio playback (`/static/music/track1.mp3` – `track3.mp3`) for independent artist previews with start/stop controls.
- Implemented SQLite event logging (`/track`) for `music_play`, `ad_claim`, `wifi_scan`, and `partner_inquiry` interactions.

## v1.0 — Core Offline Kiosk Server & Telemetry
- Built initial Flask web server (`app.py`), SQLite analytics database (`kiosk_analytics.db`), and JSON stats endpoint (`/stats`)
