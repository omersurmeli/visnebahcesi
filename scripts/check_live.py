#!/usr/bin/env python3
"""Low-volume post-deployment HTTPS, headers and public SEO reachability check."""
import ssl, urllib.request, urllib.error, json, time, sys, xml.etree.ElementTree as ET
from urllib.parse import urlparse
BASE="https://visnebahcesi.com"
headers=("strict-transport-security","content-security-policy","x-frame-options","x-content-type-options","referrer-policy","permissions-policy")
report={}
for path in ("/","/robots.txt","/sitemap.xml","/visne-cesitleri.html","/gizlilik.html"):
    url=BASE+path
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"VisneBahcesi-Public-Healthcheck/1.0"}),timeout=15,context=ssl.create_default_context()) as r:
            data=r.read(2000000)
            entry={"status":r.status,"final":r.url,"https":urlparse(r.url).scheme=="https"}
            if path=="/":
                entry["headers"]={h:r.headers.get(h) for h in headers}
                entry["meta_csp"]=b'http-equiv="Content-Security-Policy"' in data
            if path=="/sitemap.xml":
                entry["urls"]=len(ET.fromstring(data).findall(".//{*}loc"))
            report[path]=entry
    except Exception as e:
        report[path]={"error":str(e)}
try:
    with urllib.request.urlopen("http://visnebahcesi.com/",timeout=15) as r:
        report["http_redirect"]={"final":r.url,"https":urlparse(r.url).scheme=="https"}
except Exception as e:
    report["http_redirect"]={"error":str(e)}
print(json.dumps(report,ensure_ascii=False,indent=2))
with open("live-audit.json","w",encoding="utf-8") as f:
    json.dump(report,f,ensure_ascii=False,indent=2)
ok=all(v.get("https") and v.get("status",200)==200 for v in report.values())
sys.exit(0 if ok else 1)
