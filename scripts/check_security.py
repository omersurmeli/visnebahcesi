#!/usr/bin/env python3
"""Local, non-invasive publication security checks. No network, no secrets printed."""
import re
import sys
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/"_site"
errors=[]
warnings=[]
class Audit(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.name=name
        self.csp=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="meta" and a.get("http-equiv","").lower()=="content-security-policy":
            self.csp+=1
            if "object-src 'none'" not in a.get("content","") or "script-src 'self'" not in a.get("content",""):
                errors.append(self.name+": weak/missing CSP baseline")
        if tag=="a" and a.get("target")=="_blank" and "noopener" not in a.get("rel","").split():
            errors.append(self.name+": unsafe external link")
        if tag in ("script","iframe","img","link","source","video","audio"):
            for k in ("src","href","poster"):
                if (a.get(k) or "").lower().startswith("http://"):
                    errors.append(self.name+": mixed-content resource")
        if any(k.lower().startswith("on") for k,v in attrs):
            warnings.append(self.name+": inline event handler requires review")
        if tag=="img" and "alt" not in a:
            warnings.append(self.name+": image missing alt")
for page in sorted(SITE.glob("*.html")):
    p=Audit(page.name)
    p.feed(page.read_text(encoding="utf-8"))
    if p.csp!=1:
        errors.append(page.name+": CSP count not 1")
for name in ("bahcem-cloud-config.js","bahcem-sheets-config.js"):
    if not re.search(r"enabled\s*:\s*false", (SITE/name).read_text(encoding="utf-8")):
        errors.append(name+": integration enablement requires dedicated security review")
for f in SITE.rglob("*"):
    if f.is_file() and (f.name.startswith(".env") or f.suffix.lower() in (".sql",".pem",".key",".p12",".md",".py",".ts") or ".git" in f.parts or "supabase" in f.parts):
        errors.append("non-public file in staged output: "+str(f.relative_to(SITE)))
    if f.is_file() and f.suffix.lower() in (".js",".html"):
        data=f.read_text(encoding="utf-8")
        for pattern in (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",r"\bgh[pousr]_[A-Za-z0-9]{30,}\b",r"\bgithub_pat_[A-Za-z0-9_]{30,}\b",r"\bsb_secret_[A-Za-z0-9_-]{20,}\b",r"\bsk_live_[A-Za-z0-9]{20,}\b"):
            if re.search(pattern,data):
                errors.append(str(f.relative_to(SITE))+": possible credential pattern")
for item in sorted(set(warnings)):
    print("REVIEW:",item)
for item in errors:
    print("SECURITY ERROR:",item)
print("Security baseline:",len(list(SITE.glob("*.html"))),"pages;",len(errors),"errors;",len(set(warnings)),"review warnings")
sys.exit(bool(errors))
