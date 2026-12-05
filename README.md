# ATX Local Pulse — Air-Gapped Community & Edge-AI Kiosk OS

An offline-first, edge-computing digital kiosk operating system built with **Python (Flask)**, **OpenCV**, **SQLite**, and **HTML5/CSS3/JavaScript**. Designed for independent coffee shops, venues, and neighborhood hubs to spotlight local Austin/Round Rock musicians alongside hyper-local business deals and an interactive offline neighborhood map—while capturing privacy-safe engagement telemetry without cloud dependencies.

## Key Features (v6.1)
- **3-Column Touchscreen Interface (`index.html`):**
  - **Neighborhood Deals & Host Wi-Fi:** Displays local sponsor offers and one-tap guest Wi-Fi QR codes.
  - **Air-Gapped Interactive Neighborhood Map:** Self-contained percentage-coordinate map overlay supporting custom local map graphics (`/static/map/neighborhood.png`) and clickable color-coded pins (*You Are Here*, *Local Deals*, *Music Venues*) that generate instant mobile walking-direction QR codes.
  - **Local Artist Audio Deck:** Plays offline `.mp3` track previews (`/static/music/track1-3.mp3`) with playback controls and engagement logging.
- **Server-Side Python QR Engine (`/qr`):** Generates crisp `PNG` QR codes dynamically in memory (`qrcode[pil]` + `io.BytesIO`) with zero external JavaScript CDNs or disk writes.
- **Privacy-First Edge-AI Foot-Traffic Counter (`people_counter.py`):** Background OpenCV Haar-cascade detector that counts anonymous viewer attention in RAM and immediately discards every frame (zero video/images saved, zero PII), posting debounced `camera_impression` events to `/track`.
- **Visual Advertiser & Host ROI Dashboard (`/dashboard`):** Transforms SQLite telemetry into KPI cards (*Camera Impressions*, *Total Screen Taps*, *QR Deals Claimed*, *Music Previews*, *Guest Wi-Fi Scans*, and *Tap-Through Rate %*) with a rolling **Last 30 Days vs. All-Time** filter.
- **PIN-Protected Local CMS (`/admin` & `/login`):** Touchscreen keypad authentication protecting `/admin` and `/dashboard`, allowing operators to update sponsors, guest Wi-Fi strings, track titles, and map pin coordinates (`config.json`) directly on the device without editing code.
- **1-Click Windows Kiosk Launcher (`start_kiosk.bat`):** Boots the Flask server, OpenCV background tracker, and Chrome in locked `--kiosk` full-screen mode from a single shortcut.

## Tech Stack
- **Backend & QR Generation:** Python 3.12, Flask, SQLite3, `qrcode[pil]`, Pillow
- **Edge Computer Vision:** OpenCV (`opencv-python<5`)
- **Frontend UI:** HTML5, CSS3 Grid, Vanilla JavaScript (zero external CDN dependencies)
- **Target Hardware:** 2-in-1 Convertible Touchscreen Laptop (Tent Mode) or Mini PC + Commercial Touchscreen

## Project Structure
```text
atx-kiosk-os/
├── app.py                # Flask web server, PIN auth, JSON CMS, QR generator, & SQLite APIs
├── people_counter.py     # Background OpenCV zero-storage foot-traffic impression counter
├── start_kiosk.bat       # 1-click launcher for backend services + Chrome --kiosk mode
├── templates/
│   ├── index.html        # 3-column customer-facing touchscreen UI & interactive map
│   ├── dashboard.html    # Advertiser & host venue ROI analytics dashboard
│   ├── admin.html        # Local content & map pin configuration manager
│   └── login.html        # Touchscreen numeric PIN keypad
├── static/
│   ├── map/              # Custom local neighborhood map image (neighborhood.png)
│   └── music/            # Local artist MP3 previews (ignored in git)
├── CHANGELOG.md          # Engineering logs & root-cause troubleshooting history
└── README.md
```

## Quick Start
1. **Install dependencies (Python 3.12):**
   ```bash
   py -3.12 -m pip install flask qrcode[pil] "opencv-python<5"
   ```
2. **Launch Full Kiosk Stack (Windows):**
   Double-click `start_kiosk.bat` (or run `py -3.12 app.py` and `py -3.12 people_counter.py` separately and open `http://127.0.0.1:5000`).
3. **Operator Access:**
   Tap **ROI Dashboard** or **Admin** in the footer and enter the configured `ADMIN_PIN` (default: `2026`).

## Roadmap
- [x] **v1.0 – v2.1:** Offline Flask/SQLite core, local audio preview deck, and server-side Python QR generation
- [x] **v3.0 – v4.2:** OpenCV zero-storage webcam impression counter and 30-day/All-Time ROI dashboard
- [x] **v5.0 – v6.1:** PIN-protected `/admin` CMS, air-gapped interactive neighborhood map, and 1-click launcher
- [ ] **v7.0:** Hardware deployment onto a 2-in-1 convertible touchscreen laptop in Tent Mode with BIOS/OS lockdown and 30-day pilot trial in Round Rock / Austin

---
Built by **bkad-labs** start date 12/3/2026• See [CHANGELOG.md](CHANGELOG.md) for detailed architecture and troubleshooting logs.
