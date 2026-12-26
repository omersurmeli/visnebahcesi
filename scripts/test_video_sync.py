#!/usr/bin/env python3
"""Offline fixtures for the public video catalog parser and safe renderer."""
from datetime import datetime, timezone
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
from sync_video_library import CHANNEL, KNOWN_ID, NS, parse_feed, render_page, SCHEMA, guides

ROOT=Path(__file__).resolve().parents[1]
NOW=datetime(2026,12,25,12,tzinfo=timezone.utc)

def entry(id="abcDEF12345", title="Vişne budama", channel=CHANNEL, date="2026-12-25T08:00:00Z", description=""):
    return f'<entry><yt:videoId>{id}</yt:videoId><yt:channelId>{channel}</yt:channelId><title>{escape(title)}</title><published>{date}</published><media:group><media:description>{escape(description)}</media:description></media:group></entry>'

def feed(*entries, channel=CHANNEL):
    return ('<feed xmlns="'+NS["a"]+'" xmlns:yt="'+NS["yt"]+'" xmlns:media="'+NS["m"]+'"><yt:channelId>'+channel+'</yt:channelId>'+''.join(entries)+'</feed>').encode()

class VideoSyncTests(unittest.TestCase):
    def test_valid_entries_and_filters(self):
        items=parse_feed(feed(entry(),entry("00000000000","Kış",description="Vişne yetiştiriciliği"),entry("11111111111","Başka konu"),entry("22222222222","Vişne gelecekte",date="2027-01-01T00:00:00Z"),entry(KNOWN_ID,"Vişne kış bakımı")),NOW)
        self.assertEqual({x["id"] for x in items},{"abcDEF12345","00000000000"})
        self.assertEqual(items[0]["date"],"2026-12-25")
        self.assertIn(("Budama ve terbiye","budama.html"),guides("Vişne budaması"))
    def test_feed_level_short_channel_id(self):
        self.assertEqual(len(parse_feed(feed(entry(),channel=CHANNEL[2:]),NOW)),1)
        with self.assertRaises(ValueError):
            parse_feed(feed(entry(channel=CHANNEL[2:]),channel=CHANNEL[2:]),NOW)
        with self.assertRaises(ValueError):
            parse_feed(feed(entry(),channel=CHANNEL[2:]+"x"),NOW)
    def test_invalid_channels_ids_and_duplicate(self):
        for data in (feed(entry(channel="wrong")),feed(entry(),channel="wrong"),feed(entry("bad")),feed(entry(),entry()),b'<!DOCTYPE feed [<!ENTITY x "bad">]><feed/>'):
            with self.subTest(data=data),self.assertRaises((ValueError,ET.ParseError)):
                parse_feed(data,NOW)
    def test_safe_idempotent_render(self):
        source=(ROOT/"videolar.html").read_text(encoding="utf-8")
        title='Vişne <script>alert(1)</script> & "özel"'
        items=parse_feed(feed(entry(title=title)),NOW)
        result=render_page(source,items)
        self.assertIn('data-video-id="abcDEF12345"',result)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;",result)
        self.assertNotIn("<script>alert(1)</script>",result)
        self.assertIn("2 video</p>",result)
        self.assertEqual(result,render_page(result,items))
        schema=json.loads(SCHEMA.search(result).group(2))
        self.assertEqual(schema["mainEntity"]["numberOfItems"],2)
        self.assertEqual(schema["mainEntity"]["itemListElement"][0]["name"],title)
        empty=render_page(result,[])
        self.assertNotIn('data-video-id="abcDEF12345"',empty)
        self.assertIn('id="kis-bakimi"',empty)
    def test_no_foreign_resources(self):
        result=render_page((ROOT/"videolar.html").read_text(encoding="utf-8"),parse_feed(feed(entry()),NOW))
        self.assertIn('href="https://www.youtube.com/watch?v=abcDEF12345"',result)
        self.assertNotIn("youtube.com/embed/",result)
        self.assertNotIn("i.ytimg.com",result)

if __name__=="__main__":
    unittest.main()
