#!/usr/bin/env python3
"""Low-volume post-deployment HTTPS, headers and public SEO reachability check."""
import ssl, urllib.request, urllib.error, json, time, sys, re, xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse, urljoin
BASE="https://visnebahcesi.com"
headers=("strict-transport-security","content-security-policy","x-frame-options","x-content-type-options","referrer-policy","permissions-policy")
report={}
social_urls = ["https://www.youtube.com/@visnebahcesitv","https://www.instagram.com/visnebahcesitv/","https://www.facebook.com/1445078068697876/","https://www.tiktok.com/@visnebahcesitv"]
# The push-triggered public monitor may start before Pages publishes a new release.
# Check new release-specific paths only when the deploy workflow explicitly requests it.
expect_video_library="--expect-video-library" in sys.argv
expected_video_ids=set(re.findall(r'data-video-id="([A-Za-z0-9_-]{11})"', (Path(__file__).resolve().parents[1]/"videolar.html").read_text(encoding="utf-8"))) if expect_video_library else set()
paths=("/","/robots.txt","/sitemap.xml","/visne-cesitleri.html","/gizlilik.html","/iletisim.html")
if expect_video_library:
    paths+=("/videolar.html","/assets/video-kis-bakimi-DkoWQ3H8mHA.jpg")
for path in paths:
    url=BASE+path
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"VisneBahcesi-Public-Healthcheck/1.0"}),timeout=15,context=ssl.create_default_context()) as r:
            data=r.read(2000000)
            entry={"status":r.status,"final":r.url,"https":urlparse(r.url).scheme=="https"}
            if path=="/":
                entry["headers"]={h:r.headers.get(h) for h in headers}
                entry["meta_csp"]=b'http-equiv="Content-Security-Policy"' in data
            if path in ("/","/iletisim.html"):
                entry["social_links_present"]=all(('href="'+url+'"').encode("utf-8") in data for url in social_urls)
            if expect_video_library and path=="/":
                entry["video_library_present"]=b'href="videolar.html"' in data
            if expect_video_library and path=="/videolar.html":
                entry["video_library_present"]=b'href="https://www.youtube.com/shorts/DkoWQ3H8mHA"' in data and b'src="assets/video-kis-bakimi-DkoWQ3H8mHA.jpg"' in data and set(re.findall(rb'data-video-id="([A-Za-z0-9_-]{11})"',data)) == {v.encode() for v in expected_video_ids}
                entry["video_count"]=len(expected_video_ids)
            if expect_video_library and path=="/assets/video-kis-bakimi-DkoWQ3H8mHA.jpg":
                entry["video_library_present"]=r.headers.get("Content-Type","").startswith("image/jpeg") and data.startswith(b"\xff\xd8")
            if path=="/sitemap.xml":
                entry["urls"]=len(ET.fromstring(data).findall(".//{*}loc"))
            report[path]=entry
    except Exception as e:
        report[path]={"error":str(e)}
# Test the HTTP response itself before following the redirect. Use the same
# transparent health-check user agent as the HTTPS requests above.
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def check_http_redirect():
    url="http://visnebahcesi.com/"
    opener=urllib.request.build_opener(NoRedirect())
    req=urllib.request.Request(url, headers={"User-Agent": "VisneBahcesi-Public-Healthcheck/1.0"})
    result={"https": False}
    try:
        try:
            response=opener.open(req, timeout=15)
        except urllib.error.HTTPError as exc:
            # urllib raises HTTPError for redirects when automatic following is disabled.
            response=exc
        with response as r:
            status=r.code
            location=r.headers.get("Location")
            result.update({"redirect_status":status, "location":location})
        if status not in (301, 302, 303, 307, 308) or not location:
            result["error"]=f"Expected HTTP redirect; received {status}"
            return result
        target=urljoin(url,location)
        parsed=urlparse(target)
        if parsed.scheme!="https" or parsed.hostname not in ("visnebahcesi.com","www.visnebahcesi.com"):
            result["error"]="HTTP redirect does not point to the site's HTTPS address"
            return result
        with urllib.request.urlopen(urllib.request.Request(target,headers={"User-Agent":"VisneBahcesi-Public-Healthcheck/1.0"}),timeout=15,context=ssl.create_default_context()) as r:
            final=urlparse(r.url)
            result.update({"status":r.status,"final":r.url,"https":final.scheme=="https" and final.hostname in ("visnebahcesi.com","www.visnebahcesi.com")})
    except Exception as exc:
        result["error"]=str(exc)
    return result

report["http_redirect"]=check_http_redirect()
print(json.dumps(report,ensure_ascii=False,indent=2))
ok=all(v.get("https") and v.get("status",200)==200 and v.get("social_links_present",True) and v.get("video_library_present",True) for v in report.values())
missing=[h for h in headers if not report.get("/",{}).get("headers",{}).get(h)]
report["summary"]={"https_and_reachability_pass":ok,"missing_http_security_headers":missing,"html_csp_present":report.get("/",{}).get("meta_csp",False)}
with open("live-audit.json","w",encoding="utf-8") as f:
    json.dump(report,f,ensure_ascii=False,indent=2)
print("HTTPS and reachability:", "PASS" if ok else "FAIL")
print("Missing HTTP security headers:", ", ".join(missing) or "none")
if not ok:
    print("::error::Canlı erişim, sosyal bağlantılar veya zorunlu HTTPS yönlendirmesi başarısız; dağıtım sonucu ile güvenlik denetimini ayrı değerlendirin.")
if missing:
    print("::warning::Eksik HTTP güvenlik başlıkları: "+", ".join(missing))
sys.exit(0 if ok else 1)
