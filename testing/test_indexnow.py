#!/usr/bin/env python3
"""Offline tests for testing/indexnow_ping.py. Run: python3 testing/test_indexnow.py"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import indexnow_ping as m

xml = '<urlset><url><loc>https://x/a/</loc><lastmod>2026-12-07</lastmod></url><url><loc>https://x/b/</loc><lastmod>2026-12-06</lastmod></url></urlset>'
cur = m.parse_sitemap(xml)
assert cur == {"https://x/a/": "2026-12-07", "https://x/b/": "2026-12-06"}, cur
assert m.changed(cur, {}) == ["https://x/a/", "https://x/b/"]
assert m.changed(cur, {"https://x/a/": "2026-12-06", "https://x/b/": "2026-12-06"}) == ["https://x/a/"]
assert m.changed(cur, dict(cur)) == []
assert m.changed(cur, dict(cur), everything=True) == list(cur)
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
k = m.find_key(root)
assert k and len(k) == 32, "key file missing from src/root"
with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, "src", "root"))
    open(os.path.join(d, "src", "root", "0" * 32 + ".txt"), "w").write("1" * 32)
    assert m.find_key(d) is None  # content must equal the file name
print("indexnow tests ok")
