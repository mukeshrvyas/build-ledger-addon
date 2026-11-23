# Third-party components

Build Ledger's own code (`build_ledger/www/index.html`, `build_ledger/www/server.py`, the add-on scripts) contains no copied third-party source code. The components below are **not** stored in this repository. They are downloaded at image build time by `build_ledger/fetch_vendor.py` (checksum-verified against the npm registry) or, if that fails, loaded by the browser from jsDelivr. Their licence files are bundled at `/app/www/vendor/licenses/` inside the add-on image.

| Component | Version | Used for | Licence | Source |
|---|---|---|---|---|
| Tesseract.js | 5.1.1 | Reading text from receipt / business-card photos | Apache License 2.0 | https://github.com/naptha/tesseract.js |
| tesseract.js-core | 5.1.1 | WebAssembly build of the Tesseract OCR engine | Apache License 2.0 | https://github.com/naptha/tesseract.js-core |
| English trained data (`eng.traineddata`, 4.0.0_best_int) | via @tesseract.js-data/eng 1.0.0 | OCR language model | Apache License 2.0 (Tesseract OCR project); npm packaging MIT | https://github.com/tesseract-ocr/tessdata |
| qrcode-generator | 1.4.4 | QR code shown when turning on two-factor authentication | MIT | https://github.com/kazuhikoarase/qrcode-generator |
| Python 3.11 (`python:3.11-slim` image) | 3.11 | Runs the add-on server (standard library only) | PSF License (plus Debian package licences) | https://www.python.org |

Standard algorithms implemented in the app's own code (they are published specifications, not copied code):
CRC-32 and the ZIP file format (PKWARE APPNOTE), TOTP (RFC 6238), Base32 (RFC 4648). Encryption (AES-GCM, PBKDF2, SHA-256) uses the browser's built-in Web Crypto API.

The workshop tool-lifetime estimates in the Tools screen are general rules of thumb written for this app.
