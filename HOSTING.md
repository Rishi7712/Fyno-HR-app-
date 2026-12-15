# Hosting Fyno HR from GitHub (for the tech team)

The full app is in this repository. Employee data, logins and the encryption key are **not** in Git; they live in the server's `data/` folder.

## 1. Server
- Linux (Ubuntu 22.04+), 1 vCPU, 2 GB RAM, 20 GB disk, with Docker and the Docker Compose plugin.
- DNS: an A record `hr.fyno.io` pointing to the server's IP. Ports 80 and 443 open.
- Outbound HTTPS to `script.google.com` and `*.googleusercontent.com` (Google Sheet / Apps Script). If the app sends email through Gmail instead, also `smtp.gmail.com` on port 465 or 587.

## 2. Get the code and start it
```bash
sudo apt update && sudo apt install -y docker.io docker-compose-plugin git
git clone https://github.com/rishimuni7773/Fyno-HR-app-.git fyno-hr && cd fyno-hr
# deploy/Caddyfile        → set the site address to hr.fyno.io
# docker-compose.yml      → set PUBLIC_URL to https://hr.fyno.io
sudo docker compose up -d --build
curl -s http://127.0.0.1:5050/healthz        # {"ok": true, ...}
```
Caddy gets the HTTPS certificate automatically once DNS points to the server.

## 3. Bring over the existing data (from Rishi's laptop)
1. On the laptop, close the app and copy the folder `%LOCALAPPDATA%\FynoHR\data`.
2. On the server: `sudo docker compose down`, put its contents into `fyno-hr/data/` (so `data/hr.sqlite3`, `data/secret.key` and `data/files/` exist), then `sudo docker compose up -d`.

Skip this to start fresh: open https://hr.fyno.io and create the first account with **rishi@fyno.io** (the app only accepts the owner's email).

## 4. After it's running (Rishi, in the app)
- Sign in with rishi@fyno.io.
- Settings → Onboarding form email → **App's public address** = `https://hr.fyno.io`.
- Settings → Onboarding Google Sheet: should say **Script up to date ✓**.
- Team access: add colleagues (they get view-only access).

## 5. Updates
```bash
cd fyno-hr && git pull && sudo docker compose up -d --build
```
The `data/` folder is kept.

## 6. Must-do
- **Daily backup** of `data/`, including `data/secret.key`. Without that key the stored documents can't be read. Give Rishi a copy.
- Keep this repository **private**. Never commit `data/`; `.gitignore` already excludes it.
- Only one or two people should have server login access.
- Public paths: `/join/*`, `/sign/*`, `/form11/u/*` and `/static/*` must be reachable from outside. Everything else can be limited to the office/VPN (see `deploy/SERVER_SETUP.md` for details and a Caddy example).
