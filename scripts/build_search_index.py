#!/usr/bin/env python3
"""Generate a small same-origin search catalogue from the public sitemap."""
import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title = ""
        self.description = ""

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "meta" and attr.get("name", "").lower() == "description":
            self.description = attr.get("content", "")

    def handle_data(self, data):
        if self.in_title:
            self.title += data

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False


def write_index(root, output):
    root = Path(root)
    pages = []
    for loc in ET.parse(root / "sitemap.xml").findall(".//{*}loc"):
        url = urlparse(loc.text.strip())
        path = url.path.lstrip("/") or "index.html"
        if url.scheme != "https" or url.netloc != "visnebahcesi.com" or not re.fullmatch(r"[a-z0-9-]+\.html", path):
            raise ValueError(f"Unexpected public sitemap URL: {loc.text}")
        meta = Metadata()
        meta.feed((root / path).read_text(encoding="utf-8"))
        title = re.sub(r"\s*\|\s*Vişne Bahçesi\s*$", "", meta.title).strip()
        if not title or not meta.description.strip():
            raise ValueError(f"Missing search metadata in {path}")
        pages.append([path, title, meta.description.strip()])
    if len({item[0] for item in pages}) != len(pages):
        raise ValueError("Duplicate search paths")
    Path(output).write_text(
        "// Generated from sitemap.xml and page metadata; do not edit.\n"
        + "window.VISNE_SEARCH_INDEX=" + json.dumps(pages, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    print(f"Search catalogue: {len(pages)} pages")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    write_index(root, root / "site-search-index.js")
