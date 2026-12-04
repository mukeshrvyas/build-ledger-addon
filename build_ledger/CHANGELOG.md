# Changelog

All notable changes to the Build Ledger add-on. The newest version is at the top. Home Assistant shows this file when an update is available.

## 1.0.8 - 2026-12-04

### Added
- **Multi-factor authentication (MFA)** replaces two-factor authentication. Sign-in can need your password plus:
  - one or more **authenticator apps** (e.g. one per phone or tablet),
  - **passkeys and security keys** (fingerprint, face, PIN or YubiKey), with each signature checked against the key saved when it was added,
  - single-use **recovery codes**.
- Choose **Password + 1 extra method** or **Password + 2 different extra methods**.
- Removing a method, going back to 1 method, or making new recovery codes first asks you to confirm with a current method.
- **Diagrams** (yEd .graphml with PNG previews) in `docs/diagrams/`: architecture, MFA sign-in, end-to-end encryption, data flow and sync, what each tab does, how the tabs connect.

### Changed
- Existing two-factor setups are converted automatically: the same authenticator app and recovery codes keep working.
- More → Security shows the MFA status. The new Multi-factor authentication card lists your methods with when each was added and last used.
- Forgot password (recovery key) turns MFA off, as it did for two-factor.

## 1.0.7 - 2026-12-03

### Added
- This changelog: Home Assistant now shows what changed when you update the add-on.

## 1.0.6 - 2026-12-03

### Added
- **Receipt scanning reads each line separately.** It understands shop receipts, tax invoices with Qty / Description / Unit price / Amount columns, hardware dockets with item codes, "2 @ $3.50" and per-kg quantity lines, barcode lines and discounts.
- Receipt review screen: numbered lines; edit the description, stock item, quantity, unit and total of every line before anything is saved; unit cost shown for each line (with and without GST).
- Receipt review: unrecognised lines are listed with **Add as item**.
- Receipt review: **Scan another page** for long dockets; all photos are kept with the purchase.
- **Edit stock items**: name, unit and low-stock alert. The item's purchase lines are renamed too.
- **Edit stock lots**: date, quantity bought, total paid (before GST) and on-hand count. A price change also updates the projects that used the lot and the original purchase line. Lots that haven't been used can be added or removed.
- **Search stock** (any case, every word must match, e.g. "screw") in Use stock and on the Stock tab.
- **Charge to this project**: when using stock, charge a different total (e.g. the whole pack). Stock left keeps its own unit cost.
- **Edit** stock lines on a project: quantity, lot, charge and date. **Use the calculated cost** resets the charge.

### Changed
- Use stock: pick the item by searching, with a calculated-cost preview before adding.
- Stock item screen shows every lot and the projects the item was used in.
- Common reading mistakes in amounts are corrected automatically (e.g. "S12.50", "12.5O", "12,50").

### Fixed
- Tax invoices and dockets: quantity and unit price no longer end up in the description with quantity 1.
- Text just above the total line is no longer dropped from the review screen.

## 1.0.5 - 2026-11-24

### Added
- User guide and administrator guide, on GitHub and in the app under **More → Help**. They are also available from the Help screen before signing in.

## 1.0.4 - 2026-11-23

### Security
- The sync server now requires a sign-in token on every request. Previously, leaving out the token let anyone read or overwrite a vault.
- The server stores only a hash of a slow, password-derived token, never a fast password hash. Older server files are upgraded automatically on first sync.
- The plaintext password is no longer kept inside the encrypted vault.

### Added
- **Register once, sync automatically.** The server address is entered once at sign-up; afterwards sign-in needs only username and password, and the sign-in screen shows (read-only) which server is used.
- Automatic sync after changes, every 30 seconds, when returning to the app and when back online. Changes from several devices are merged item by item.
- Joining from a new device restores your data from the server.
- **More → Server sync**: change server (move data so other devices follow, or start fresh and keep/delete the old copy) and turn off sync (keep or delete the server copy).
- Password changes apply to all your devices; other devices ask once for the new password.
- **Scan receipt → stock** (first version), with a review screen before adding.
- **Erase this device**.
- Backup copy of the local vault in the browser database.

### Changed
- The scanning and QR-code libraries are bundled with the add-on (checksum-verified) instead of loaded from the internet.
- Add-on options (server URL, app name, APK) are now used.
- The server handles several requests at once, saves files safely and rejects oversized or malformed requests.

### Fixed
- Dates use your local date instead of UTC (entries before ~10 am no longer get yesterday's date).
- "Include photos and documents" option in exports.
- Merge items text, Help text, README and uninstall notes.

### Removed
- armhf architecture (no base image exists for it).

## 1.0.3 - 2026-11-10

- First published version: projects, stock with FIFO lots, tools, vendors, purchases, customers, invoices with GST, reports, encrypted storage, two-factor authentication, recovery key, export and import.
