#!/usr/bin/env python3
"""Download the third-party browser libraries the app uses and serve them from the add-on itself,
so scanning works without the phone fetching code from a CDN at runtime.

Every package is checked against its published npm sha512 integrity before use. If the download
fails (no internet while the add-on is built) the app falls back to the same versions on jsDelivr.

Usage: fetch_vendor.py <www_dir>
"""
import base64, hashlib, io, os, sys, tarfile, urllib.request

PKGS = [
    # (tarball, sha512 integrity, {path in tarball: destination under vendor/})
    ("https://registry.npmjs.org/tesseract.js/-/tesseract.js-5.1.1.tgz",
     "sha512-lzVl/Ar3P3zhpUT31NjqeCo1f+D5+YfpZ5J62eo2S14QNVOmHBTtbchHm/YAbOOOzCegFnKf4B3Qih9LuldcYQ==",
     {"package/dist/tesseract.min.js": "tesseract/tesseract.min.js",
      "package/dist/worker.min.js": "tesseract/worker.min.js",
      "package/LICENSE.md": "licenses/tesseract.js-LICENSE.md"}),
    ("https://registry.npmjs.org/tesseract.js-core/-/tesseract.js-core-5.1.1.tgz",
     "sha512-KX3bYSU5iGcO1XJa+QGPbi+Zjo2qq6eBhNjSGR5E5q0JtzkoipJKOUQD7ph8kFyteCEfEQ0maWLu8MCXtvX5uQ==",
     {"package/tesseract-core-lstm.wasm.js": "tesseract-core/tesseract-core-lstm.wasm.js",
      "package/tesseract-core-simd-lstm.wasm.js": "tesseract-core/tesseract-core-simd-lstm.wasm.js",
      "package/LICENSE": "licenses/tesseract.js-core-LICENSE"}),
    ("https://registry.npmjs.org/@tesseract.js-data/eng/-/eng-1.0.0.tgz",
     "sha512-mbTumm6KQPUHyzTPQaF3ObXYnx0SqqfV2nabqFVQBwD6Kl7PhGSLSzOlfFTWy0P3BjghaSKA2W9GB19Jk+ZcTg==",
     {"package/4.0.0_best_int/eng.traineddata.gz": "lang/eng.traineddata.gz"}),
    ("https://registry.npmjs.org/qrcode-generator/-/qrcode-generator-1.4.4.tgz",
     "sha512-HM7yY8O2ilqhmULxGMpcHSF1EhJJ9yBj8gvDEuZ6M+KGJ0YY2hKpnXvRD+hZPLrDVck3ExIGhmPtSdcjC+guuw==",
     {"package/qrcode.js": "qrcode/qrcode.js"}),
]


def main(www):
    out = os.path.join(www, "vendor")
    for url, integrity, files in PKGS:
        data = urllib.request.urlopen(url, timeout=120).read()
        got = "sha512-" + base64.b64encode(hashlib.sha512(data).digest()).decode()
        if got != integrity:
            raise SystemExit(f"integrity mismatch for {url}")
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
            for src, dst in files.items():
                member = tf.extractfile(src)
                if member is None:
                    raise SystemExit(f"{src} missing in {url}")
                path = os.path.join(out, dst)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as f:
                    f.write(member.read())
        print("vendored", url.rsplit("/", 1)[-1])
    with open(os.path.join(out, "licenses", "eng.traineddata-NOTICE.txt"), "w") as f:
        f.write("eng.traineddata (tessdata 4.0.0_best_int) from the Tesseract OCR project, "
                "Apache License 2.0, https://github.com/tesseract-ocr/tessdata. "
                "Packaged by @tesseract.js-data/eng (MIT).\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/app/www")
