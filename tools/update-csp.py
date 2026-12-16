#!/usr/bin/env python3
"""Recompute the sha256 of each page's inline <script> and write it into the page's CSP meta tag.

Run after any change to the inline script, otherwise the browser blocks it:
    python3 tools/update-csp.py
"""
import base64, hashlib, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
for page in ("index.html", "v1/index.html"):
    path = ROOT / page
    html = path.read_text(encoding="utf-8")
    scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
    if len(scripts) != 1:
        raise SystemExit(f"{page}: expected one inline <script>, found {len(scripts)}")
    digest = base64.b64encode(hashlib.sha256(scripts[0].encode("utf-8")).digest()).decode()
    new, n = re.subn(r"script-src 'sha256-[^']*'", f"script-src 'sha256-{digest}'", html)
    if n != 1:
        raise SystemExit(f"{page}: CSP meta with script-src hash not found")
    if new != html:
        path.write_text(new, encoding="utf-8")
    print(f"{page}: sha256-{digest}")
