# ATX Local Pulse — Offline-First Community Kiosk OS

An interactive, edge-computing digital kiosk operating interface built with **Python (Flask)**, **SQLite**, and **HTML/CSS/JavaScript**. Designed for local venues, coffee shops, and community hubs to showcase independent Austin musicians alongside hyper-local neighborhood offers—while tracking real-time engagement completely offline.

## Why This Project Exists
Public smart-city kiosks and commercial indoor screens rely on constant cloud connectivity and passive video loops. **ATX Local Pulse** takes an **offline-first, privacy-focused edge architecture** approach:
- **Zero-Downtime Local Execution:** Runs locally on Linux/Windows kiosk hardware so venue Wi-Fi dropouts never interrupt playback or touchscreen responsiveness.
- **Proof-of-Engagement Analytics:** Logs every touchscreen tap, coupon claim, and track preview into a local SQLite database (`kiosk_analytics.db`) with a JSON telemetry endpoint (`/stats`) for transparent advertiser reporting.
- **Privacy-by-Design:** Built to pair with local OpenCV edge-vision models that count anonymous passerby impressions in RAM without recording or storing video or personally identifiable information (PII).

## Tech Stack
- **Backend & Telemetry:** Python 3, Flask, SQLite3
- **Frontend Kiosk UI:** HTML5, CSS3, Vanilla JavaScript (designed for Chromium `--kiosk` full-screen mode)
- **Target Edge Hardware:** Mini PC / Raspberry Pi 5 + 22" Capacitive Touchscreen + USB Audio & Webcam

## Project Structure
```text
atx-kiosk-os/
├── app.py                # Flask web server, SQLite initialization, and /track + /stats APIs
├── templates/
│   └── index.html        # Full-screen touch interface (Local Deals + Indie Music Deck)
└── README.md
```

## Quick Start (Local Development)
1. **Install dependencies:**
   ```bash
   python -m pip install flask
   ```
2. **Run the Kiosk server:**
   ```bash
   python app.py
   ```
3. **Open in Kiosk Mode:**
   Navigate to `http://127.0.0.1:5000` in Chrome or Edge and press `F11` for full-screen kiosk view. View live interaction metrics at `http://127.0.0`.

## Roadmap
- [x] **Phase 1:** Core offline-first Flask backend, SQLite interaction tracker, and dual-zone touch UI
- [x] **Phase 2:** Local MP3 audio preview player + dynamic QR code generation for mobile coupon/playlist handoff
- [ ] **Phase 3:** OpenCV/YOLO edge-AI anonymous foot-traffic & dwell-time counter (zero-storage RAM processing)
- [ ] **Phase 4:** OS/BIOS lockdown hardening and deployment onto surplus commercial touchscreen hardware in the Austin/Round Rock area

See [CHANGELOG.md](CHANGELOG.md) for engineering notes and version history.
---
Built by **bkad-labs** Dec3rd2026
