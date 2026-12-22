#!/usr/bin/env python3
"""Offline tests for testing/indexnow_ping.py. Run: python3 testing/test_indexnow.py"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import indexnow_ping as m

xml = (
    "<urlset>"
    "<url><loc>https://x/a/</loc><lastmod>2026-12-07</lastmod></url>"
    "<url><loc>https://x/b/</loc><lastmod>2026-12-06</lastmod></url>"
    "<url><loc>https://x/c/</loc></url>"
    "</urlset>"
)
cur = m.parse_sitemap(xml)
assert cur == {"https://x/a/": "2026-12-07", "https://x/b/": "2026-12-06", "https://x/c/": ""}, cur
assert m.changed(cur, {}) == ["https://x/a/", "https://x/b/", "https://x/c/"]
assert m.changed(cur, {"https://x/a/": "2026-12-06", "https://x/b/": "2026-12-06", "https://x/c/": ""}) == ["https://x/a/"]
assert m.changed(cur, dict(cur)) == []
assert m.changed(cur, dict(cur), everything=True) == list(cur)

pages = {
    "https://x/a/": "<html>alpha</html>",
    "https://x/b/": "<html>bravo</html>",
    "https://x/c/": "<html>charlie</html>",
}

def fetch_html(u):
    return pages[u]

# First run: every URL is new.
todo, state, deferred = m.select(cur, {}, fetch_html, cap=100)
assert todo == ["https://x/a/", "https://x/b/", "https://x/c/"], todo
assert deferred == []
assert state["https://x/a/"]["lm"] == "2026-12-07"

# Same lastmod + stored hash: nothing to submit, and we do not need to trust lastmod alone.
hashed = {u: {"lm": cur[u], "h": m.page_hash(pages[u])} for u in cur}
todo, state, deferred = m.select(cur, hashed, fetch_html)
assert todo == [], todo

# lastmod bumped but HTML unchanged: skip (the nightly lastmod anti-pattern).
bumped = dict(cur)
bumped["https://x/a/"] = "2026-12-22"
todo, state, deferred = m.select(bumped, hashed, fetch_html)
assert todo == [], todo
assert state["https://x/a/"]["lm"] == "2026-12-22"
assert state["https://x/a/"]["h"] == hashed["https://x/a/"]["h"]

# Real content change: submit that URL only.
pages["https://x/b/"] = "<html>bravo changed</html>"
bumped["https://x/b/"] = "2026-12-22"
todo, state, deferred = m.select(bumped, hashed, fetch_html)
assert todo == ["https://x/b/"], todo

# Old lastmod-only state still works: lastmod change triggers a hash check.
old = {"https://x/a/": "2026-12-07", "https://x/b/": "2026-12-06", "https://x/c/": ""}
pages["https://x/b/"] = "<html>bravo</html>"
todo, state, deferred = m.select(cur, old, fetch_html)
assert todo == [], todo  # hashes missing, lastmod same -> fetch, store hash, skip submit

# Cap: extra changed URLs are deferred and keep old state.
many = {f"https://x/{i}/": "2026-12-01" for i in range(5)}
pages_many = {u: f"<html>{u} v1</html>" for u in many}
sent_many = {u: {"lm": "2026-12-01", "h": m.page_hash(pages_many[u])} for u in many}
for u in many:
    pages_many[u] = f"<html>{u} v2</html>"
    many[u] = "2026-12-02"
todo, state, deferred = m.select(many, sent_many, lambda u: pages_many[u], cap=2)
assert len(todo) == 2, todo
assert len(deferred) == 3, deferred
for u in deferred:
    assert state[u]["h"] == sent_many[u]["h"]

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
k = m.find_key(root)
assert k and len(k) == 32, "key file missing from src/root"
with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, "src", "root"))
    open(os.path.join(d, "src", "root", "0" * 32 + ".txt"), "w").write("1" * 32)
    assert m.find_key(d) is None  # content must equal the file name
print("indexnow tests ok")
