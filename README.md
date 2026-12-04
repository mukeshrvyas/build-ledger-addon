# Build Ledger Add-on for Home Assistant

**Guides:** [User guide](build_ledger/www/docs/USER_GUIDE.md) · [Administrator guide](build_ledger/www/docs/ADMIN_GUIDE.md) (both are also in the app under **More → Help**) · [Diagrams (yEd)](docs/diagrams/README.md) · [Changelog](build_ledger/CHANGELOG.md)

End-to-end encrypted cost tracker for art and woodwork builds: projects, stock (with FIFO lots), tools, vendors, purchases, customer invoices, GST and reports. Data is encrypted in the browser before it is stored or synced. The server only ever holds ciphertext.

## Installation

1. Add this repository to Home Assistant:
   - Go to **Settings → Add-ons → Add-on Store**
   - Click the **three dots (⋮)** → **Repositories**
   - Paste: `https://github.com/mukeshrvyas/build-ledger-addon`
   - Click **Add**
2. Install **Build Ledger** from the add-on list.
3. Optional: set **Server URL** in the add-on configuration to the public address of the add-on (your Cloudflare domain, e.g. `https://build-ledger.yourdomain.com`). It is used as the suggested sync address when someone signs up.
4. Click **Start**, then open the add-on's address (port 8099, or your Cloudflare domain) in a browser.

Updates: when a new version is published here, Home Assistant shows an update for the add-on. Updating keeps all data: browser data stays in each browser, and server copies stay in `/config/build_ledger/data/`.

## Configuration

| Option | Description |
|--------|-------------|
| Server URL | Public address of this add-on, e.g. `https://build-ledger.yourdomain.com`. Suggested as the sync server on sign-up. Leave empty to suggest the address the page was opened from. |
| App Name | Name shown in the app and browser tab. Default: Build Ledger |
| APK Enabled | Offer the Android app download on the Help screen (only if the file exists) |
| APK Path | Path of the APK inside the add-on, default `/app/www/apk/build-ledger.apk` |

## Accounts and sync

- **Sign up** with a username and password. Tick "Sync my data between devices" and enter the server URL. This is the only time you enter it.
- **Sign in** afterwards with just your username and password. The sign-in screen shows (read-only) whether sync is on and which server is used. Sync then runs automatically: after changes, every 30 seconds while the app is open, and when the app comes back to the foreground.
- **More devices:** sign up on the new device with the same username, password and server URL. Your data is restored from the server. Changes from all devices are merged record by record.
- **More → Server sync** lets you:
  - **Change server**: *move* the data (other devices follow automatically), or start the new server from this device and *delete* or *keep* the old server copy.
  - **Turn off sync**: keep the server copy (other devices can continue) or delete it (other devices stop syncing and keep their own data).
- Photos and documents are stored on the device where they were added and are not synced.

## Scanning receipts into stock

**Stock → Scan receipt** (also in Books → Purchases and in the New purchase form). Take or choose a photo of the receipt, docket or invoice. The app reads it on the device and puts **each line on its own card**: shop receipts, tax invoices with Qty / Description / Unit price / Amount columns, hardware dockets with item codes, "2 @ $3.50" and per-kg lines, and discounts. Check and edit every line (description, stock item, quantity, unit, total), untick lines you don't want, add unrecognised lines, or scan another page. Then choose **Add to inventory**, **Enter manually** or **Cancel**. The vendor, receipt number, date and GST are filled in from the receipt, and the photos can be kept with the purchase.

## Stock and project costs

- **Edit stock**: tap an item on the Stock tab to edit its name, unit and low-stock level, or a lot's date, quantity, total paid and on-hand count. Project costs and purchase lines follow the change.
- **Search**: type part of a name (any case) in Use stock or on the Stock tab, e.g. `screw` lists every screw item.
- **Charge a different total**: when using stock on a project you can charge, say, the whole $4 pack for one item. The 3 left stay in stock at $1 each. Stock lines on a project can be edited later (quantity, lot, charge, date).

## Security

- Data key: random AES-256-GCM key, wrapped with your password (PBKDF2-SHA-256, 600,000 rounds) and with a recovery key.
- Server sign-in uses a separate token derived from the password (PBKDF2, 600,000 rounds). The server stores only a SHA-256 of that token, never the password or a fast hash of it.
- Optional **multi-factor authentication (MFA)**: authenticator apps, passkeys and security keys, single-use recovery codes; sign-in can require 1 or 2 extra methods. Plus auto-lock.

## Uninstall

1. Go to **Settings → Add-ons → Build Ledger** and click **Uninstall**. This removes the add-on and its container.
2. Home Assistant does **not** delete files the add-on wrote to your configuration folder. To remove the synced (encrypted) server copies too, delete the folder `/config/build_ledger/` (for example with the File editor or Samba add-on).
3. Data stored in each browser stays there until you use **More → Erase this device** or clear the site's data in that browser.

## Mobile app (APK)

Put `build-ledger.apk` in `build_ledger/www/apk/` before building the add-on and leave **APK Enabled** on. The Help screen then offers it at `https://your-domain/apk/build-ledger.apk`.

## Requirements

- Home Assistant OS or Supervised (amd64, armv7 or aarch64)
- An https address for the add-on (e.g. Cloudflare Tunnel). Browsers only allow encryption on https or localhost.

## Development

`build_ledger/www/server.py` runs anywhere with Python 3.9+:

```bash
cd build_ledger/www
python3 ../fetch_vendor.py .      # optional: local copy of the OCR / QR libraries
DATA_DIR=/tmp/bl-data PORT=8099 python3 server.py
# open http://localhost:8099
```

## License

MIT, see [LICENSE](LICENSE). Third-party components: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
