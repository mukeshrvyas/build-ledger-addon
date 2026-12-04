# Build Ledger — Administrator Guide

This guide is for the person who installs and runs Build Ledger on Home Assistant. It covers installation, configuration, secure remote access, sync, backups, updates, troubleshooting and removal.

---

## Contents

1. How it works
2. Requirements
3. Install the add-on
4. Configure the add-on
5. Make it reachable over https
6. First account and adding users
7. Sync server operations
8. Data locations and backups
9. Updating
10. Monitoring and logs
11. Security notes
12. Troubleshooting
13. Android app (APK)
14. Uninstalling
15. Reference

---

## 1. How it works

```
 Phones / computers (browser)                Home Assistant
 ┌──────────────────────────┐   https      ┌────────────────────────────────┐
 │ Build Ledger web app      │ ───────────► │ Build Ledger add-on (port 8099)│
 │ - encrypts all data       │              │ - serves the app               │
 │ - keeps a full local copy │ ◄─────────── │ - stores one encrypted vault   │
 └──────────────────────────┘   sync        │   per sync user                │
                                            └────────────────────────────────┘
```

- The add-on is a small Python web server. It serves the app and stores **encrypted** sync copies.
- Each device keeps its own full, encrypted copy of the data in the browser. The server never receives passwords or readable data, so **you cannot see, reset or recover a user's data as administrator**.
- Users sign in with a username and password. Users who turn on sync get one encrypted vault file each on the server.

---

## 2. Requirements

| Item | Requirement |
|---|---|
| Home Assistant | Home Assistant OS or Supervised (the add-on store is needed) |
| CPU architecture | amd64, aarch64 (e.g. Raspberry Pi 4/5 with 64-bit OS) or armv7 |
| Disk | About 150 MB for the add-on image, plus a few MB per sync user |
| Network | Internet access while the add-on is installed or updated (to download the receipt-scanning engine). Not needed afterwards. |
| Address | An **https** address for remote use. Browsers only allow the app's encryption on https or `localhost`. |

---

## 3. Install the add-on

1. In Home Assistant, go to **Settings → Add-ons → Add-on Store**.
2. Click **⋮ (top right) → Repositories**.
3. Add `https://github.com/mukeshrvyas/build-ledger-addon` and click **Add**, then **Close**.
4. Refresh the page if needed. Find **Build Ledger** in the store and click it.
5. Click **Install**. Home Assistant builds the add-on on your machine, which takes a few minutes the first time.
6. Turn on **Start on boot** (and optionally **Watchdog**).
7. Set the options (section 4), then click **Start**.
8. Check the **Log** tab. You should see `Serving Build Ledger on port 8099`.

Test locally: on a computer on the same network, open `http://<home-assistant-ip>:8099`. The app loads, but it will say it needs a secure connection. That is expected over plain http. Set up https (section 5) before creating accounts.

---

## 4. Configure the add-on

Go to **Settings → Add-ons → Build Ledger → Configuration**.

| Option | Default | Description |
|---|---|---|
| `server_url` | empty | The public https address of this add-on, e.g. `https://build-ledger.yourdomain.com`. It is suggested as the sync server when users sign up. If empty, the app suggests the address it was opened from. |
| `app_name` | `Build Ledger` | Name shown in the app header and browser tab. |
| `apk_enabled` | `true` | Offer the Android app download on the Help screen, if the APK file exists (section 13). |
| `apk_path` | `/app/www/apk/build-ledger.apk` | Location of the APK inside the add-on. |

Click **Save** and **restart** the add-on for changes to apply.

**Network port.** The add-on listens on 8099. To expose a different host port, change it under **Configuration → Network**. The container side stays 8099.

---

## 5. Make it reachable over https

Users need an https address, both on the home network and away from home. Choose one option.

### Option A: Cloudflare Tunnel (recommended; no open router ports)

1. Install the **Cloudflared** add-on (community add-on) and link it to your Cloudflare account and domain, following that add-on's instructions.
2. Add a public hostname, for example `build-ledger.yourdomain.com`, pointing to the service `http://homeassistant:8099` (or `http://<home-assistant-ip>:8099`).
3. Open `https://build-ledger.yourdomain.com`. The app should load without the secure-connection warning.
4. Put this address in the add-on's `server_url` option and restart the add-on.

If you protect the hostname with **Cloudflare Access**, users sign in to Access in the browser first. Sync from the app then works in that browser. Devices that sync from a *different* address cannot pass Access, so either leave the hostname unprotected (the app's own encryption and sign-in protect the data) or have all devices use this same address.

### Option B: Reverse proxy with your own certificate

Use the **NGINX Proxy Manager** add-on (or your existing proxy) to forward `https://build-ledger.yourdomain.com` to `http://<home-assistant-ip>:8099`, with a Let's Encrypt certificate. Forward the router's port 443 to the proxy. Allow request bodies of at least **25 MB**.

### Note on Home Assistant Cloud (Nabu Casa)

The Nabu Casa remote URL only forwards Home Assistant itself, not add-on ports, so it cannot be used for Build Ledger.

### Keep one address

The browser keeps each user's local data **per address**. If users open the app at a different address later (new domain, IP instead of name), the app starts empty there. With sync on, signing up again with the same username, password and server URL restores the data.

---

## 6. First account and adding users

There is no separate admin account. Each person creates their own account in the app.

1. Open the https address and choose **Create account**.
2. Choose a username and a password (at least 10 characters).
3. Leave **Sync my data between devices** ticked to store an encrypted copy on this add-on. The server URL is filled in from `server_url`. It is entered once only.
4. Save the recovery key.

**Multiple users.** Each username is a separate account with its own encrypted vault on the server. Users cannot see each other's data. To share one business's data across people, they sign in with the same username and password on their devices.

**Usernames are claimed by the first device to sync.** Afterwards, the server only accepts that account's sign-in token.

**Forgotten passwords.** Users reset their own password with their recovery key (**Forgot password?**). An administrator cannot reset passwords or decrypt data.

---

## 7. Sync server operations

### What the server stores

One file per sync user: `/config/build_ledger/data/vault_<username>.json`, containing:

- `rev`: version number, increased on every change
- `authh`: SHA-256 of the user's sign-in token (derived from the password with 600,000 PBKDF2 rounds)
- `vault`: the encrypted data
- or `state: "deleted"` (the user deleted the server copy) / `state: "moved"` with a `url` (the user moved to another server)

### Moving users to a new server

Users do this themselves under **More → Server sync → Change server → Move my data to the new server**. The old server keeps only a pointer, so the user's other devices switch automatically. Keep the old server running for a while, until every device has opened the app once.

If you are moving Home Assistant itself, you can instead copy `/config/build_ledger/data/` to the new machine (or restore a backup, section 8). As long as the address stays the same, users notice nothing.

### Removing a user's server copy

Preferred: the user chooses **More → Turn off sync → Delete it from the server**. Their other devices then stop syncing and keep their own data.

As administrator, you can delete `vault_<username>.json`. Devices then upload their copy again on the next sync. To stop that, the user must turn off sync.

### Legacy files

Files written by version 1.0.3 store an older password hash. They are upgraded automatically the first time the user's device syncs with version 1.0.4 or later.

---

## 8. Data locations and backups

| Data | Where | Included in Home Assistant backups |
|---|---|---|
| Encrypted sync copies | `/config/build_ledger/data/` (inside the Home Assistant configuration folder) | Yes: full backups, or partial backups that include **Home Assistant** configuration |
| Add-on settings | Home Assistant add-on configuration | Yes, when the add-on is included |
| Each user's local data, photos and documents | In each browser on each device | No: users export their own backups (**More → Export everything (encrypted)**) |

Recommendations:

- Keep Home Assistant's scheduled backups on, and copy them off the machine.
- Ask users to export an encrypted backup from time to time. It is the only backup of **photos and documents**, which are not synced.
- A server backup on its own cannot be read without the users' passwords. That is by design.

**Restoring.** Restore the Home Assistant backup, or copy the `vault_*.json` files back into `/config/build_ledger/data/` and restart the add-on.

---

## 9. Updating

When a new version is published on GitHub, Home Assistant shows **Update** on the add-on (check under **Settings → Add-ons**, or click **Check for updates** in the store).

1. Optional: take a Home Assistant backup first.
2. Click **Update**. The add-on is rebuilt and restarted.
3. Users get the new version the next time they open or reload the app.

Updates never touch users' browser data or the files in `/config/build_ledger/data/`. If a release changes how data is stored, the app migrates it automatically on the user's next sign-in.

### Version history

The full list of changes is in `build_ledger/CHANGELOG.md`. Home Assistant shows it in the update dialog.

| Version | Changes |
|---|---|
| 1.0.8 | Multi-factor authentication (MFA) replaces two-factor: several authenticator apps, passkeys and security keys, recovery codes, and an option to require 2 different extra methods. Existing 2FA setups are converted automatically. yEd diagrams of the app added in `docs/diagrams/`. |
| 1.0.7 | Changelog shown in Home Assistant when updating. |
| 1.0.6 | Receipt scanning reads each line separately on shop receipts, tax invoices and dockets (quantity, unit price, item codes, quantity lines, discounts, multi-page); every line can be edited before it is added. Stock items and lots can be edited. Keyword search in Use stock and on the Stock tab. A project can be charged a different total for stock used (e.g. a whole pack) while the stock left keeps its unit cost; stock entries on a project can be edited. |
| 1.0.5 | User guide and administrator guide, in the repository and in the app (More → Help). |
| 1.0.4 | Secure sync server (token sign-in), server URL entered once with automatic sync, change server / turn off sync with move/keep/delete, receipt scanning, bundled scanning libraries, many fixes. |
| 1.0.3 | First published version. |

---

## 10. Monitoring and logs

- **Log tab** of the add-on: one line per request (time, path, status). Sign-in tokens are never logged.
- Health check: `https://your-address/api/ping` returns `{"ok": true}`.
- Configuration check: `https://your-address/api/config` shows the app name, suggested server URL and whether the APK is offered.

Status codes you may see:

| Code | Meaning |
|---|---|
| 200 | OK |
| 401 | Request without sign-in token (e.g. someone probing the API) |
| 403 | Wrong token: normal right after a password change on another device |
| 404 | No server copy yet for that username |
| 409 | Two devices synced at the same moment. The device merges and retries automatically. |
| 410 | The user deleted their server copy |
| 413 | Upload larger than 25 MB |

---

## 11. Security notes

- **End-to-end encryption.** Data is encrypted with AES-256-GCM in the browser. The key is protected by the user's password (PBKDF2-SHA-256, 600,000 rounds) and by a recovery key.
- **Multi-factor authentication (MFA)** is set up by each user in the app: authenticator apps (TOTP, RFC 6238), passkeys and security keys (WebAuthn; the app saves the public key and checks each signature, the site and the signature counter), and single-use recovery codes stored as hashes. Users can require 1 or 2 extra methods. MFA protects signing in on each device; the data itself stays protected by the password-based encryption. Passkeys are tied to the address (domain) they were added at, which is another reason to keep one stable https address.
- **Server sign-in** uses a separate token derived from the password. The server keeps only a hash of that token, so a stolen server file cannot be used to guess passwords quickly.
- Requests without a valid token are refused. File writes are atomic, and each user's file is locked during writes.
- The API allows cross-origin requests on purpose: it uses no cookies, only an explicit token header, and devices may sync with a server at another address.
- Only `index.html`, the guides and the bundled libraries are served. Directory listings and server code are not.
- The receipt-scanning engine (Tesseract.js) and the QR-code library are downloaded from the npm registry when the add-on is built, and checked against published checksums. Scanning runs entirely on the user's device.
- Keep Home Assistant and the add-on updated, and use https only.

---

## 12. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| "Encryption needs a secure connection" | The app was opened over http. Use the https address (section 5). |
| A user lost their MFA device | They sign in with their password and a recovery code, then remove the lost method in More. Without codes: with sync on, they can use **Forgot password?** with their recovery key (turns MFA off), or erase the device and sign up again with their sync username and password. An administrator cannot turn off a user's MFA, because it is stored inside their encrypted data. |
| Users can't reach the server when signing up | Check the add-on is running (`/api/ping`), the URL is correct and starts with `https://`, and the tunnel/proxy is up. |
| "This username already exists on that server with a different password" | The username was already used on this server. Use the account's password, or choose another username. |
| Sync status "The server did not accept your sign-in" | The password was changed on another device. The user enters the current password when asked. |
| Sync status "Offline" | The device can't reach the server. Changes are kept and sent automatically later. |
| Receipt lines read wrongly | Users can correct every line on the review screen, add unrecognised lines, scan another page, and later edit items and lots in Stock. Flat, well-lit photos of the whole receipt work best. |
| Receipt scanning fails on first use | The scanning engine could not load. Check the add-on log at install time for `WARNING: could not bundle scanning libraries`; if present, reinstall or update while Home Assistant has internet access. Without the bundled files, the app falls back to downloading the engine from the internet. |
| App looks empty at a new address | Browser data is kept per address. With sync on, sign up again with the same username, password and server URL to restore. |
| Add-on won't start | Check the Log tab. Make sure port 8099 isn't used by another add-on, or change the host port under **Network**. |
| Upload fails with 413 | The data exceeds 25 MB. This is rare, because photos and documents are not synced. Ask the user to export a backup and contact the developer. |

---

## 13. Android app (APK)

If you have an Android wrapper app (`build-ledger.apk`):

1. Before installing or updating the add-on from a copy of the repository, put the file at `build_ledger/www/apk/build-ledger.apk`, or set `apk_path` to its location inside the add-on.
2. Keep `apk_enabled` on.
3. The sign-in **Help** screen then shows **Download the Android app**, linking to `https://your-address/apk/build-ledger.apk`.

---

## 14. Uninstalling

1. **Settings → Add-ons → Build Ledger → Uninstall.** This removes the add-on and its container.
2. Home Assistant does **not** delete files the add-on wrote to the configuration folder. To remove the encrypted sync copies, delete `/config/build_ledger/` (for example with the File editor, Studio Code Server or Samba add-on).
3. Remove the repository (**Add-on Store → ⋮ → Repositories**) and the tunnel/proxy hostname if no longer needed.
4. Users' browser data remains on their devices until they use **More → Erase this device**. Ask them to export a backup first.

---

## 15. Reference

### Server API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/ping` | Health check |
| GET | `/api/config` | App name, suggested server URL, APK availability |
| GET / PUT / DELETE | `/api/vault` | Read, write (with `baseRev`), or delete a user's encrypted vault (headers `X-User`, `X-Auth`) |
| POST | `/api/vault/move` | Replace a vault with a pointer to a new server |
| POST | `/api/auth/rotate` | Change the stored token after a password change (`X-New-Auth`) |

### Files in the repository

| Path | Purpose |
|---|---|
| `build_ledger/config.yaml` | Add-on manifest (version, options, port) |
| `build_ledger/Dockerfile` | Image build |
| `build_ledger/fetch_vendor.py` | Downloads and verifies the scanning and QR libraries |
| `build_ledger/run.sh` | Start-up script |
| `build_ledger/CHANGELOG.md` | Changes in each version, shown by Home Assistant when updating |
| `build_ledger/www/server.py` | Web and sync server |
| `build_ledger/www/index.html` | The app |
| `build_ledger/www/docs/` | This guide and the user guide (also shown in the app under More → Help) |
| `docs/diagrams/` | yEd (.graphml) diagrams with PNG previews: architecture, MFA sign-in, encryption, data flow, tabs, how tabs connect |

### Running outside Home Assistant (testing)

```bash
cd build_ledger/www
python3 ../fetch_vendor.py .          # optional: local scanning/QR libraries
DATA_DIR=/tmp/bl-data PORT=8099 python3 server.py
# open http://localhost:8099
```
