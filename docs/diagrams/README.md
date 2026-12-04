# Build Ledger diagrams (yEd)

Open the `.graphml` files in **yEd** (free: https://www.yworks.com/products/yed, or yEd Live in the browser). The layout is already set; you can move things, restyle them, or use **Layout → Hierarchical / Orthogonal** in yEd. Each `.png` is a preview of the same diagram.

| File | Shows |
|---|---|
| `01-architecture-overview` | The whole system: your devices, the app running in the browser (screens, costing, scanning, encryption, storage, sync), the Home Assistant add-on and its data, backups, and updates from GitHub |
| `02-mfa-sign-in` | Signing in step by step: password and key derivation, attempt limits, MFA with passkeys, authenticator codes or recovery codes, 1 or 2 extra methods; setting up methods; how the old 2FA carries over |
| `03-end-to-end-encryption` | Which keys exist, what each one encrypts, what is stored on the device, what reaches the server (only ciphertext and a token hash), and what never leaves the device |
| `04-data-flow-and-sync` | Saving a change, automatic sync, merging, conflicts and retries, a second device picking up the change, moved or deleted server copies |
| `05-tab-capabilities` | Everything each tab (Projects, Stock, Tools, Books, Reports, More) can do |
| `06-how-tabs-connect` | How a receipt becomes a purchase, stock lots, project costs, an invoice and the reports, and how tools, settings, documents and sync tie in |

To change a diagram, edit `make_diagrams.py` and run `python3 docs/diagrams/make_diagrams.py` (Pillow is needed for the previews only), or edit the `.graphml` directly in yEd.
