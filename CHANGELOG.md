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
