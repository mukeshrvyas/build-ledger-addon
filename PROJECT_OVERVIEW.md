# Build Ledger — Project Overview

> Current add-on version: **1.0.8** (4 Dec 2026). Previous review baseline: v1.0.3 @ `40ee7df`.

Build Ledger is an end-to-end encrypted cost tracker for art and woodwork builds, packaged as a **Home Assistant OS add-on**. A small Python server serves a single-page web app and stores one encrypted vault per sync user, so data can sync between devices. All business data is encrypted **in the browser**: the server only ever sees ciphertext.

---

## 1. Repository layout

```
build-ledger-addon/
├── README.md                 Install, configuration, sync, scanning, uninstall
├── PROJECT_OVERVIEW.md       This file
├── THIRD_PARTY_NOTICES.md    Libraries used and their licences
├── LICENSE                   MIT
├── docs/diagrams/            yEd .graphml diagrams + PNG previews + make_diagrams.py
├── repository.yaml           HA add-on repository manifest
└── build_ledger/
    ├── CHANGELOG.md          Changes per version (newest first); shown by HA in the update dialog
    ├── config.yaml           HA add-on manifest (version, arch, port 8099, options)
    ├── Dockerfile            python:3.11-slim; bundles OCR/QR libraries at build time
    ├── fetch_vendor.py       Downloads + checksum-verifies Tesseract.js, core, eng data, qrcode-generator
    ├── run.sh                Entry point (timestamped logs)
    └── www/
        ├── server.py         Static files + vault API (stdlib only)
        ├── index.html        The entire app (HTML + CSS + JS, no build step)
        └── docs/
            ├── USER_GUIDE.md   End-user guide (shown in the app: More → Help → User guide)
            └── ADMIN_GUIDE.md  Install / configure / operate guide (More → Help → Administrator guide)
```

---

## 2. Features

Bottom navigation: **Projects · Stock · Tools · Books · Reports · More**

- **Projects**: costs from stock (FIFO lots, keyword search, optional charge override that leaves stock unit costs untouched, editable afterwards), tool depreciation (with auto-charged accessories), labour/travel/other; margin and suggested price; invoices.
- **Stock**: items with lots (each lot keeps its own unit cost), low-stock alerts, duplicate detection, merge, keyword search, **edit item** (name/unit/alert) and **edit lot** (date/qty/total/on hand; updates project entries and the linked purchase line).
- **Tools**: price ÷ expected lifetime per unit of use, built-in lifetime suggestions.
- **Books**: vendors, customers, purchases (GST inclusive/exclusive/none; stock cost is ex-GST), customer invoices with GST, paid/unpaid.
- **Scan receipt → stock**: photo → on-device OCR → rows re-joined from text positions (tilt-corrected) → parser for shop receipts, tax-invoice columns, dockets with item codes, quantity/weight lines, discounts and common misreads → review screen (numbered editable lines with unit-cost hints, unrecognised lines addable, extra pages) → **Add to inventory**, **Enter manually** or **Cancel**.
- **Documents and photos** on any record (encrypted, stored on the device only).
- **Reports**: sales, GST summary, customer summary/details, purchases, vendor details, project profit, stock by lot/item; CSV export and print.
- **More**: business settings, **server sync management**, MFA (authenticator apps, passkeys / security keys, recovery codes; 1 or 2 extra methods), recovery key, password change, auto-lock, encrypted/plain export, import, **Help (User guide, Administrator guide)**, erase this device.
- **Guides** (new in 1.0.5): the Markdown files in `build_ledger/www/docs/` are the single source. GitHub renders them, and the app fetches and renders them in More → Help and on the sign-in Help screen, so one edit updates both.

---

## 3. Architecture

```
┌──────────────────────── Browser / phone (each device) ───────────────────────┐
│ index.html                                                                    │
│  db (in memory while unlocked) ── save() ─► stamp changes (_u, _del)          │
│     └─► AES-GCM vault ─► localStorage + IndexedDB backup copy                 │
│  documents ─► AES-GCM ─► IndexedDB (device only)                              │
│  sync engine: GET server copy ─► decrypt ─► merge ─► PUT (baseRev)            │
└──────────────────────────────────────┬───────────────────────────────────────┘
                                       ▼ HTTPS, headers X-User / X-Auth (token)
┌──────────────── Home Assistant add-on container (port 8099) ─────────────────┐
│ server.py (threaded)                                                          │
│   GET  /api/ping, /api/config                                                 │
│   GET/PUT/DELETE /api/vault   POST /api/vault/move   POST /api/auth/rotate    │
│ Storage: /config/build_ledger/data/vault_<user>.json (atomic writes)          │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 3.1 Encryption and sign-in
| Piece | Detail |
|---|---|
| Data key (DEK) | Random AES-256-GCM key, shared by all devices of a sync account |
| Password → KEK | PBKDF2-SHA-256, 600,000 rounds; wraps the DEK |
| Recovery key | 160-bit Base32; PBKDF2 100,000 rounds; wraps the same DEK |
| Server token | PBKDF2-SHA-256(password, "buildledger-auth\|" + username, 600,000) → 256-bit hex. Server stores only SHA-256(token) |
| Vault blob | `{v:3, mt, salt, iter, pw, rs, iv, ct}`; `ct` = AES-GCM(JSON `{db, auth}`), AAD `"vault"`; `mt` = time the password/recovery wrapping last changed |
| MFA | `AUTH.mfa = {need: 1|2, factors: [...]}`. Factor types: TOTP (RFC 6238, ±1 step, replay-protected, a factor can't count twice) and passkey / security key (WebAuthn, ES256 or RS256; public key stored, signature verified in the browser with Web Crypto together with challenge, origin, RP-ID hash, user-present flag and signature counter). Recovery codes: 8 single-use, SHA-256 hashed in `AUTH.rec`. Removing a method, lowering to 1 or new codes needs a current method. Old `AUTH.totp` is converted on sign-in. MFA gates the sign-in screen; the data stays encrypted by the password-wrapped key. |

### 3.2 Sync design
- **Register once.** The server URL is entered at sign-up (or once when turning sync on). It is stored inside the encrypted vault, and as non-secret text `{user, url, on}` for the read-only notice on the sign-in screen. Sign-in needs only username and password.
- **Automatic.** Sync runs after sign-in, 4 s after a change, every 30 s while open, on returning to the app and when the network comes back.
- **Stock entries on projects** (`db.uses`): `qty`, allocations per lot `al:[{lid,qty,cost}]`, `cost` (what the project is charged) and, since 1.0.6, `ovr:1` when the charge was set by hand. Lots keep `qty`, `rem` and unit cost `uc`, so an override never changes stock value.
- **Merge.** Every record carries `_u` (last change time) and deletions are kept in `db._del` for 365 days. Newest change wins per record; a deletion wins over older edits. Pushes use `baseRev`; on conflict the device re-reads, merges and retries.
- **Joining.** A new device signing up with existing credentials downloads the account vault and uses the same key. A device that already had its own data adopts the account key when it turns sync on; documents saved under its old key stay readable and are re-encrypted in the background.
- **Password change** rotates the server token (`/api/auth/rotate`). Other devices are asked once for the new password and adopt the new wrapping.
- **Change server**: *move* (merge latest, push to the new server, leave a `moved` pointer on the old one so other devices follow), *delete old copy* (old server gets a `deleted` tombstone so other devices stop syncing and keep their data), or *keep old copy*.
- **Turn off sync**: *keep* the server copy (other devices continue) or *delete* it (tombstone, other devices stop syncing and keep their data).
- **Upgrade from 1.0.3**: legacy server files (`auth` = SHA-256 of password) are accepted once with the old hash and upgraded to token auth. The first sign-in after the upgrade asks once to confirm the server URL, because 1.0.3 never saved it.

### 3.3 Server API
| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/api/ping` | none | Health |
| GET | `/api/config` | none | `{appName, serverUrl, apk}` from add-on options |
| GET | `/api/vault` | token | Vault + `rev`; 404 none; 410 deleted; `{state:"moved",url}` |
| PUT | `/api/vault` | token | `{baseRev, vault, reset?}` → `{rev}`; 409 conflict / moved; 410 deleted |
| DELETE | `/api/vault` | token | Replace data with a deletion tombstone |
| POST | `/api/vault/move` | token | Replace data with a pointer to the new server |
| POST | `/api/auth/rotate` | token + `X-New-Auth` | Change the stored token hash |

Missing or malformed token → 401, wrong token → 403. Bodies are limited to 25 MB; bad JSON → 400. Writes are atomic and serialised per user. Directory listings and `.py` files are not served.

---

## 4. Status of the v1.0.3 review findings

| # | Finding | Status in 1.0.4 |
|---|---|---|
| 1 | Auth bypass without `X-Auth` | **Fixed**: token always required (401), constant-time compare |
| 2 | Unsalted SHA-256 of password on server | **Fixed**: PBKDF2 token; server keeps SHA-256(token); legacy files upgraded on first use |
| 3 | Plaintext password inside vault | **Fixed**: removed on first sign-in; never stored |
| 4 | Auto-sync never fired | **Fixed**: automatic sync engine |
| 5 | Server URL not remembered | **Fixed**: entered once, shown read-only at sign-in, changeable in More |
| 6 | New device couldn't pull | **Fixed**: sign-up joins the existing account |
| 7 | Blind overwrite | **Fixed**: record-level merge + `baseRev` conflict retry |
| 8 | `sha(String(AUTH))` Promise bug | **Fixed** (code removed) |
| 9 | Help implied documents sync | **Fixed**: help and More explain documents stay on the device |
| 10 | UTC dates | **Fixed**: local date |
| 11 | Broken "include documents" option | **Fixed** |
| 12 | Merge text said "averages" | **Fixed**: text corrected; unit mismatch warning added |
| 13 | "SQLite" claim, eviction risk | **Fixed**: accurate text; IndexedDB backup copy of the vault; persistent-storage request |
| 14 | Erase not reachable | **Fixed**: More → Erase this device, and from Forgot password |
| 15 | Dead pdfmake loader | **Removed** |
| 16 | Single-threaded server | **Fixed**: threaded, request timeout |
| 17 | Non-atomic writes | **Fixed**: temp file + fsync + rename, per-user lock |
| 18 | No size limit / crash on bad JSON | **Fixed**: 25 MB limit, 400 on bad input, no stack traces to clients |
| 19 | `/api/kdf` username probe; CORS `*` | **Fixed**: endpoint removed. CORS `*` kept on purpose: the API uses no cookies, only an explicit token header, and cross-origin access is needed when a device syncs with a server at another address |
| 20 | Add-on options unused | **Fixed**: read from `/data/options.json` (server URL suggestion, app name, APK link) |
| 21 | README placeholder | **Fixed** |
| 22 | Uninstall claim wrong | **Fixed**: README explains `/config/build_ledger/` must be deleted manually |
| 23 | Base image / Ingress / armhf | `armhf` removed (python:3.11-slim has no armv6 build). Ingress **not added on purpose**: browsers keep data per address, so opening via the HA sidebar would show an empty app, and the existing Cloudflare setup uses port 8099 |
| 24 | Hard-coded time zone | **Fixed**: HA's `TZ` is used; Sydney only as fallback; the app uses the device's local date |
| 25 | Runtime CDN dependencies | **Fixed**: bundled at build time with npm sha512 checks; CDN fallback uses SRI for the main scripts |

---

## 5. Testing (1.0.4)

Run from a checkout with Python 3, Playwright and Chrome:
- `test_server.py`: 12 API tests (auth, legacy upgrade, conflicts, tombstones, moves, rotation, limits, concurrency, static files, options).
- 1.0.6 features (58 checks): real OCR of a docket, supermarket receipt, tilted A4 invoice photo and tax invoice; editing every line field; other lines; second page; stock item/lot edits with cost propagation; search; charge override; editing stock used. Receipt parser: 8 layouts. Upgrade from 1.0.5 with sync on (10 checks).
- MFA (42 checks): upgrade from 1.0.7 2FA (same app + codes), second app, passkeys via a virtual authenticator, tampered key refused, replay refused, 2-method sign-in, recovery codes, removal, recovery-key reset, joined device.
- Guides in the app (21 checks): open from More and the sign-in Help screen, all sections and tables render, Contents links work, phone width, offline fallback link.
- Browser end-to-end: upgrade of a real v1.0.3 profile with no data loss (15 checks), receipt OCR on a clean scan and a phone-style photo (23), regression of all existing features (31), three devices and two servers covering join, merge, password change, move, delete, keep, turn off and offline (42).

---

## 6. Releasing a new version
1. Make the change and run the tests.
2. Add a new `## x.y.z - YYYY-MM-DD` section at the **top** of `build_ledger/CHANGELOG.md` (Added / Changed / Fixed / Security).
3. Set the same version in `build_ledger/config.yaml` and add a row to the version history in `ADMIN_GUIDE.md`.
4. Push to `main`. Home Assistant offers the update and shows the changelog.

## 7. Ideas for later
- Dashboard (month-to-date sales, profit, GST owing, low stock, unpaid invoices).
- Quotes that convert to invoices; partial payments.
- Time tracking with a timer per project.
- Optional sync of documents as encrypted blobs.
- PWA install (manifest + service worker).
