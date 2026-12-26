#!/usr/bin/env python3
"""Synchronize recent public, vişne-focused channel entries; never fetch video media."""
import argparse
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import re
import unicodedata
import urllib.request
from urllib.parse import urlparse
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CHANNEL = "UCG8rKhPPKQB4EFrP7AG4jYA"
FEED = "https://www.youtube.com/feeds/videos.xml?channel_id=" + CHANNEL
ALT_FEED = "https://www.youtube.com/xml/feeds/videos.xml?channel_id=" + CHANNEL
NS = {"a":"http://www.w3.org/2005/Atom", "yt":"http://www.youtube.com/xml/schemas/2015", "m":"http://search.yahoo.com/mrss/"}
KNOWN_ID = "DkoWQ3H8mHA"
BASE = "https://visnebahcesi.com/"
MARKER = re.compile(r"<!-- AUTO-VIDEO-START -->.*?<!-- AUTO-VIDEO-END -->", re.S)
SCHEMA = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
COUNT = re.compile(r'(<p data-video-count>)[^<]*(</p>)')
ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
MAX_BYTES = 512_000
MONTHS = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
TR = ZoneInfo("Europe/Istanbul")

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.casefold().replace("ı","i")) if not unicodedata.combining(c))

def fetch_feed():
    errors = []
    for url in (FEED, ALT_FEED):
        try:
            request = urllib.request.Request(url, headers={"User-Agent":"VisneBahcesiVideoCatalog/1.0","Accept":"application/atom+xml, application/xml, text/xml"})
            with urllib.request.urlopen(request, timeout=20) as response:
                target = urlparse(response.url)
                if target.scheme != "https" or target.hostname != "www.youtube.com":
                    raise ValueError("unexpected feed redirect")
                data = response.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                raise ValueError("feed too large")
            return parse_feed(data)
        except (OSError, ValueError, ET.ParseError) as error:
            errors.append(type(error).__name__ + ": " + str(error)[:140])
    raise RuntimeError("YouTube feed unavailable (" + "; ".join(errors) + ")")

def parse_feed(data, now=None):
    if len(data) > MAX_BYTES or b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("invalid XML")
    root = ET.fromstring(data)
    # YouTube may omit the UC prefix on the feed-level channel identifier.
    # Accept only exact representations of the configured channel; entries must
    # still carry the full channel ID to prevent publishing another channel.
    root_channel = root.findtext("yt:channelId", namespaces=NS)
    if root.tag != "{"+NS["a"]+"}feed" or root_channel not in (CHANNEL, CHANNEL[2:]):
        safe_id = root_channel if root_channel and re.fullmatch(r"[A-Za-z0-9_-]{1,32}", root_channel) else "missing/invalid"
        raise ValueError("unexpected channel feed (channelId: " + safe_id + ")")
    now = now or datetime.now(timezone.utc)
    seen, items = set(), []
    entries = root.findall("a:entry", NS)
    if len(entries) > 50:
        raise ValueError("unexpected feed size")
    for entry in entries:
        video_id = entry.findtext("yt:videoId", namespaces=NS) or ""
        channel_id = entry.findtext("yt:channelId", namespaces=NS)
        title = " ".join((entry.findtext("a:title", namespaces=NS) or "").split())
        description = entry.findtext("m:group/m:description", namespaces=NS) or ""
        published = entry.findtext("a:published", namespaces=NS) or ""
        if channel_id != CHANNEL or not ID.fullmatch(video_id) or not title or len(title) > 200:
            raise ValueError("invalid entry identity")
        if video_id in seen:
            raise ValueError("duplicate video ID")
        seen.add(video_id)
        date = datetime.fromisoformat(published.replace("Z","+00:00"))
        if date.tzinfo is None:
            raise ValueError("published date is missing timezone")
        if date > now or video_id == KNOWN_ID:
            continue
        if "visne" not in norm(title+" "+description) or "kiraz" in norm(title):
            continue  # Keep unrelated uploads off the vişne-only site.
        items.append({"id":video_id,"title":title,"date":date.astimezone(TR).date().isoformat(),"sort":date})
    return sorted(items, key=lambda item:(item["sort"],item["id"]), reverse=True)

def guides(title):
    words = norm(title)
    matches = []
    for keywords, label, link in (
        (("budama","dal kontrol"),"Budama ve terbiye","budama.html"),
        (("gubre","besleme","toprak","potasyum","azot","fosfor","kalsiyum"),"Gübreleme ve toprak analizi","gubreleme.html"),
        (("hastalik","zararli","monilya","yaprak leke"),"Bitki sağlığı rehberi","hastaliklar.html"),
        (("sulama","damlama","su stresi"),"Sulama rehberi","visne-sulama-rehberi.html"),
        (("hasat","raf omru","depolama"),"Hasat zamanı","visne-hasat-zamani.html"),
    ):
        if any(word in words for word in keywords):
            matches.append((label,link))
    return matches[:2]+[("2027 haftalık bakım programı","haftalik-visne-bakim-programi.html")]

def watch(item):
    return "https://www.youtube.com/watch?v=" + item["id"]

def render_card(item):
    video_id, title, date = item["id"], escape(item["title"]), item["date"]
    y,m,d = [int(x) for x in date.split("-")]
    links = "".join('<li><a href="'+link+'">'+label+' <span aria-hidden="true">→</span></a></li>' for label,link in guides(item["title"]))
    return f'''    <article class="video-card video-card-auto" id="video-{video_id}" data-video-id="{video_id}" aria-labelledby="title-{video_id}">
      <div class="video-details">
        <p class="video-meta"><span>Vişne Bahçesi TV</span></p>
        <h3 id="title-{video_id}">{title}</h3>
        <time datetime="{date}">{d} {MONTHS[m-1]} {y}</time>
        <a class="button button-primary video-watch" href="{watch(item)}" target="_blank" rel="noopener noreferrer"><span aria-hidden="true">▶</span> YouTube'da izle <span class="sr-only"> (yeni sekme)</span></a>
      </div>
      <div class="video-related"><h4>İlgili rehberler</h4><ul>{links}</ul></div>
    </article>'''

def render_page(source, items):
    if len(MARKER.findall(source)) != 1 or len(SCHEMA.findall(source)) != 1 or len(COUNT.findall(source)) != 1:
        raise ValueError("video library template markers missing or duplicated")
    auto = "\n".join(render_card(item) for item in items)
    output = MARKER.sub(lambda _:"<!-- AUTO-VIDEO-START -->\n"+(auto+"\n" if auto else "")+"    <!-- AUTO-VIDEO-END -->",source)
    output = COUNT.sub(lambda m:m.group(1)+str(len(items)+1)+" video"+m.group(2),output)
    match = SCHEMA.search(output)
    schema = json.loads(match.group(2))
    curated = [x for x in schema["mainEntity"]["itemListElement"] if x["url"] == BASE+"videolar.html#kis-bakimi"]
    if len(curated) != 1:
        raise ValueError("curated video missing")
    auto_items = [{"@type":"ListItem","position":i+1,"name":item["title"],"url":BASE+"videolar.html#video-"+item["id"],"item":{"@type":"WebPage","name":item["title"],"url":watch(item)}} for i,item in enumerate(items)]
    curated[0]["position"] = len(auto_items)+1
    schema["mainEntity"]["itemListElement"] = auto_items+curated
    schema["mainEntity"]["numberOfItems"] = len(auto_items)+1
    raw = json.dumps(schema, ensure_ascii=False, separators=(",",":")).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    return SCHEMA.sub(lambda m:m.group(1)+raw+m.group(3),output)

def sync(root, items):
    page = root/"videolar.html"
    source = page.read_text(encoding="utf-8")
    output = render_page(source, items)
    if output == source:
        print("Video catalog unchanged.")
        return False
    sitemap = root/"sitemap.xml"
    sm = sitemap.read_text(encoding="utf-8")
    updated, count = re.subn(r"(<loc>https://visnebahcesi\.com/videolar\.html</loc><lastmod>)[0-9-]+(</lastmod>)",lambda m:m.group(1)+datetime.now(TR).date().isoformat()+m.group(2),sm)
    if count != 1:
        raise ValueError("video sitemap entry missing")
    page.write_text(output, encoding="utf-8")
    sitemap.write_text(updated, encoding="utf-8")
    print(f"Updated catalog: {len(items)} recent automatic entries + 1 curated video.")
    return True

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe",action="store_true",help="Check availability without writing files")
    args = parser.parse_args()
    try:
        items = fetch_feed()
        print(f"Valid public channel feed: {len(items)} eligible new entries.")
        if not args.probe:
            sync(ROOT,items)
    except (RuntimeError, ValueError, ET.ParseError, OSError) as error:
        print("::warning::Video feed sync skipped; existing library preserved. " + str(error)[:350])
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
