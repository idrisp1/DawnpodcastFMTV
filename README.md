# Dawn's Resilience Podcast Platform

Immersive, browser-based broadcasting for podcasters and guests. This project couples a Flask + Socket.IO backend with modern HTML/CSS/JS frontends to deliver live WebRTC streaming, podcast distribution, and a recently added Live Broadcasts discovery tab powered by legal, open-access radio feeds.

---

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Feature Matrix](#feature-matrix)
4. [Requirements](#requirements)
5. [Setup & Local Run](#setup--local-run)
6. [Operating the Dashboards](#operating-the-dashboards)
7. [Live Broadcasts Module](#live-broadcasts-module)
8. [Project Structure](#project-structure)
9. [Development Workflow](#development-workflow)
10. [Troubleshooting](#troubleshooting)
11. [Roadmap Ideas](#roadmap-ideas)

---

## System Overview

| Audience | Experience |
| --- | --- |
| Guests | Discover 100 on-demand episodes, watch live shows, interact via reactions, join the stage, and explore curated, compliance-safe radio streams. |
| Hosts | Upload and manage episodes, customize the guest experience, run analytics, and broadcast live video/audio with WebRTC and per-guest stage control. |

The product emphasizes:
- **No-framework frontends** for transparency and ease of customization.
- **Low-latency WebRTC** for live shows and stage participation.
- **Legal public streams** embedded as a Live Broadcasts tab for inspiration or warm-up audio.
- **Developer Option panel** to surface engineering credits and engagement metrics.

---

## Architecture

| Layer | Technology | Notes |
| --- | --- | --- |
| Backend | Flask + Flask-SocketIO | REST APIs for podcasts/settings plus Socket.IO signaling for WebRTC and live chat. |
| Frontend | Vanilla HTML/CSS/JS | Templates in `templates/` with rich CSS for neon/galaxy aesthetic. |
| Real-time media | WebRTC (Chrome, Firefox, Edge, Safari support) | Uses Google STUN servers by default; each guest establishes a peer connection to the host. |
| Storage | `data.json` (JSON file) | Tracks episodes, notifications, and settings; suitable for demos. |
| Assets | `static/uploads/` | Holds uploaded podcasts, wallpapers, and profile media. |

**Ports**: Flask binds to `5110` by default (see `socketio.run`).

---

## Feature Matrix

### Guest Dashboard Highlights
- 🎧 Podcast library + player with rewind/forward/skip + volume control.
- 📚 100-card grid with quick-play, search, likes, downloads, and share actions.
- 🔔 Notifications panel with sound themes and opt-in/out toggle.
- 🌓 Theme toggle, wallpaper support, and developer showcase panel.
- 🔴 Live stream viewer with reactions, live chat, stage request queue, and MediaPipe background blur.
- 📡 **Live Broadcasts tab**: tap-to-play legal radio stations, search/filters, favorites persisted per browser.

### Host Dashboard Highlights
- 🔐 Authenticated host login.
- 🔴 Go Live tab with WebRTC preview, preflight tests, permission helper text, and stage request moderation.
- 📤 Upload podcasts (audio/video or YouTube embed) with drag-drop support.
- 📚 Manage, search, and delete episodes; analytics for plays/likes/downloads.
- 🖼️ Wallpaper + copy customization for guest landing page.
- ⚙️ Settings for welcome/about/contact content.
- 📡 **Live Broadcasts tab** (parity with guests) so producers can preload open streams and mark favorites.

---

## Requirements

- Windows 10/11 or macOS/Linux with Python 3.10+
- **Google Chrome 120+ (required).** Non-Chrome browsers are blocked to preserve WebRTC stability.
- For Windows convenience, `launch_dashboard.bat` opens the unified dashboard directly in Chrome (or alerts if Chrome is missing).

---

## Setup & Local Run

From PowerShell (or any terminal pointed at the project root):

```powershell
pip install -r requirements.txt
python app.py
```

> Hot reload is on by default (`debug=True` in `app.py`), so template or Python edits auto-refresh the running server.

### Windows one-click launcher

Prefer double-clicking? `launch_dashboard.bat` now performs the following for you:

1. Detects Python (uses `.venv\Scripts\python.exe` when available, otherwise `py`/`python`).
2. Installs `requirements.txt` automatically if Flask is missing.
3. Starts the Flask + Socket.IO server in a dedicated console window (or reuses the existing one if the port is already live).
4. Waits for `http://127.0.0.1:5110` to respond, then opens Chrome straight to `http://127.0.0.1:5110/`—the single entry point for guests and hosts.

Advanced flags:

- `SKIP_SERVER=1 launch_dashboard.bat` &nbsp;→ only open the browser (server already running elsewhere).
- `SKIP_BROWSER=1 launch_dashboard.bat` &nbsp;→ start the server but do not open a browser (useful for automated checks).

> The launcher uses the standard Windows `start` command, so closing the "DawnResilienceServer" console window will stop the backend.
> Host authentication now takes place inside the guest experience via the 🔐 **Host Login** button in the header.

Unified endpoint:
- Guests and hosts: `http://localhost:5110` (hosts authenticate from the in-page button)

Host credentials are now read from environment variables:
- `USERNAME`
- `PASSWORD`

Create a `.env` (or configure OS-level environment variables) before running the app. The provided `.env` example ships with `USERNAME=Dawn1204` and `PASSWORD=Dawnjpodcast1204!`; update those values as needed.

> Tip: If you’re using the included virtual environment, activate it first with `& .\.venv\Scripts\Activate.ps1`.

---

## Operating the Dashboards

### Guest Flow
1. Land on the neon-themed welcome section and browse episodes or search.
2. Use the Live Broadcasts tab to monitor public streams while waiting for the host.
3. When the host goes live, the “🔴 LIVE NOW” panel animates in; click **Join Stream** to connect via WebRTC.
4. Request stage access, apply video filters, send reactions, and chat live.
5. Explore the Developer Option panel for background info and engagement counters.

### Host Flow
1. From the guest landing page, click the 🔐 **Host Login** button (Chrome-only) and sign in with your credentials, then run **Test Camera/Microphone** or **Test Live Window** to verify permissions.
2. Start a live show (video or audio). Guests auto-notify and can join instantly.
3. Moderate stage requests, manage enhancements, and monitor audio levels.
4. Upload or manage episodes, update copy, and review analytics between shows.
5. Use the Live Broadcasts tab for legally compliant reference audio while prepping segments.

---

## Live Broadcasts Module

Purpose: Provide an always-available, legally safe set of open-access radio streams (WWOZ, KEXP, FIP, BBC World Service, Radio Paradise, Jazz24, etc.) inside both dashboards.

Capabilities:
- Curated catalog with metadata (city, region, genres, provider, language).
- Search text, filter by genre/region, and sort alphabetically or by metadata.
- Favorites persisted in `localStorage` so each browser remembers saved stations.
- Dedicated audio player with buffering status, volume slider, and quick favorite toggles.
- Tabbed layout (Discover vs Favorites) for tidy UX.

Usage Tips:
- Some public streams limit concurrent listeners; if buffering stalls, pick another station or retry after a moment.
- Browser autoplay rules may require a click before playback—selecting a station satisfies that gesture.
- The module does not mix with your Go Live WebRTC session; it’s purely a monitoring/discovery tool.

---

## Project Structure

```
New podcast folder/
├── app.py                    # Flask app + Socket.IO handlers + REST API
├── requirements.txt          # Python dependencies
├── launch_dashboard.bat      # Optional Chrome launcher that opens the unified entry in Chrome
├── data.json                 # Runtime data store (auto-created/updated)
├── templates/
│   ├── guest.html            # Guest dashboard UI + scripts
│   ├── host.html             # Host dashboard UI + scripts
│   └── login.html            # Legacy host authentication template (unused in default flow)
└── static/
    └── uploads/
        ├── podcasts/         # Uploaded audio/video
        ├── wallpapers/       # Global background assets
        └── profile/          # Misc profile imagery
```

---

## Development Workflow

### Running in Watch Mode
Flask’s reloader is enabled via `debug=True` in `app.py`. Restart the server after major template changes to clear Socket.IO state.

### Recommended Enhancements
- Convert `data.json` to a database layer (PostgreSQL, SQLite) for concurrency safety.
- Externalize configuration (ports, credentials, STUN/TURN servers) via environment variables.
- Add unit/integration tests for API endpoints and Socket.IO handlers (e.g., pytest + Flask testing client).

### Browser Testing Checklist
- Chrome/Edge latest (desktop)
- Firefox (to confirm WebRTC compatibility)
- Safari (ensures MediaPipe fallbacks and autoplay prompts behave)

---

## Troubleshooting

| Issue | Resolution |
| --- | --- |
| **`python app.py` fails** | Verify virtual environment is activated and dependencies installed. Check console for missing DLLs or port conflicts; change `port` in `socketio.run` if 5110 is busy. |
| **Host unable to capture camera/mic** | Confirm OS privacy permissions, ensure no other app uses the device, and run the built-in preflight tests. HTTPS is mandatory for getUserMedia outside localhost. |
| **Guests stuck on “Buffering stream…”** | This can happen if the host ended the session or a firewall blocked WebRTC. Refresh both dashboards and ensure STUN servers are reachable. |
| **Public radio stream silent** | Some broadcasters throttle connections. Try another station or wait a few seconds; the player posts status text (success, warning, error) next to the controls. |
| **Uploads rejected** | Keep files under 500 MB and ensure the `static/uploads/` tree is writeable. Unsupported codecs may fail to play in-browser even after a successful upload. |

---

## GitHub + Railway Auto-Deploy Checklist

1. **Prepare local repo**
    - Ensure `.env` is *not* committed. Secrets live only in your local environment or in Railway variables.
    - Run `git init`, add your files, and commit (`git add . && git commit -m "Initial commit"`).
    - Create a new GitHub repository (private or public) and push the local `main` branch: `git remote add origin <repo-url>` then `git push -u origin main`.

2. **Create Railway project**
    - In Railway, create a new project and choose **Deploy from GitHub**.
    - Authorize Railway to access the repo you just pushed and select it.
    - In the Railway dashboard, set the environment variables `USERNAME` and `PASSWORD` to match your `.env` values (never upload `.env`).

3. **Enable Auto Deploy**
    - Under the project’s deployment settings, toggle **Auto Deploy** for the `main` branch so every future push rebuilds the service globally.
    - Optionally add preview deployments for PR branches if you want staging environments.

4. **Service settings**
    - Command: `python app.py`
    - Root directory: project root (since backend + templates live together).
    - Expose port `5110` (Railway auto-detects Flask’s port or honor `$PORT`). Consider updating `app.py` to read `PORT` env var before production deploy.

For convenience, an empty `.railway/README.md` placeholder is included; feel free to document team-specific steps there.

---

## Roadmap Ideas
- Multi-host stage support with granular permissioning.
- Scheduled releases and automated notifications.
- OAuth or SSO for host login.
- Full-text search and tagging for episodes.
- TURN server integration for restrictive networks.
- Native mobile wrappers (Capacitor, React Native, etc.) for push notifications and offline playback.

---

**Need help or want to contribute?** Document bugs/improvements in your issue tracker of choice, or reach out to the engineering contact listed in the Developer Option panel on the guest dashboard.
