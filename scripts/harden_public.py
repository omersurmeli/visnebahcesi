#!/usr/bin/env python3
"""Build-time defence in depth for static GitHub Pages. No fake HTTP headers."""
import base64
import hashlib
import html
import re
from pathlib import Path

def harden_page(source):
    # Hash exact inline scripts (including JSON-LD); never grant unsafe-inline to scripts.
    hashes = []
    for m in re.finditer(r"<script\b([^>]*)>([\s\S]*?)</script\s*>", source, re.I):
        if re.search(r"\bsrc\s*=", m[1], re.I):
            continue
        code = m[2].replace("\r\n", "\n").replace("\r", "\n")
        digest = base64.b64encode(hashlib.sha256(code.encode("utf-8")).digest()).decode("ascii")
        hashes.append("'sha256-" + digest + "'")
    # Google/Supabase integrations are disabled. Re-review policy before enabling them.
    policy = "; ".join([
        "default-src 'self'",
        "script-src 'self' " + " ".join(sorted(set(hashes))),
        "script-src-attr 'none'",
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
        "font-src 'self' https://fonts.gstatic.com",
        "img-src 'self' data: blob: https:",
        "connect-src 'self' https://api.open-meteo.com",
        "object-src 'none'",
        "base-uri 'none'",
        "frame-src 'none'",
        "form-action 'self' https://wa.me",
        "worker-src 'self' blob:",
        "media-src 'self' blob: data:",
        "manifest-src 'self'",
    ])
    # CSP must precede resource loading. UTF-8 declaration stays first.
    charset = re.search(r"<meta\b[^>]*charset\s*=\s*[^>]+>", source, re.I)
    if not charset:
        raise ValueError("missing charset")
    meta = '<meta http-equiv="Content-Security-Policy" content="' + html.escape(policy, quote=True) + '"><meta name="referrer" content="strict-origin-when-cross-origin">'
    source = source[:charset.end()] + meta + source[charset.end():]
    def safe_link(m):
        tag = m.group(0)
        if not re.search(r"\btarget\s*=\s*['\"]_blank['\"]", tag, re.I):
            return tag
        match = re.search(r"\brel\s*=\s*(['\"])(.*?)\1", tag, re.I)
        if match:
            values = match[2].split()
            if "noopener" not in [v.lower() for v in values]:
                return tag[:match.start(2)] + " ".join(values + ["noopener"]) + tag[match.end(2):]
            return tag
        return tag[:-1] + ' rel="noopener">'
    return re.sub(r"<a\b[^>]*>", safe_link, source, flags=re.I)

def harden_directory(folder):
    for file in sorted(Path(folder).glob("*.html")):
        file.write_text(harden_page(file.read_text(encoding="utf-8")), encoding="utf-8")
