#!/usr/bin/env python3
"""Build-time QA for _site (run after Eleventy). Fails (exit 1) when a built page shows template junk:
  - leaked Nunjucks/Liquid syntax in visible HTML: {# #}, {% %}, {{ }} (text inside <script>, <style>,
    <code>, <pre>, tag attributes and HTML comments is ignored, so JSON-LD and code samples don't trip it)
  - a newsletter card (section.nlcard) whose heading or subtext is empty or literally "true"/"false"
    (the Nov 2026 bug: .md pages rendered includes with Liquid, so `nlh or "..."` became `true`)
  - a newsletter card without the Beehiiv form placeholder (div.bhf[data-bhform])
  - a <script type="application/ld+json"> block that isn't valid JSON (breaks rich results / answer engines)
  - a <meta name="description"> outside 120-155 characters (Bing flags too short / too long)
  - sitemap skill lastmod values that are all the same calendar day (nightly stamp anti-pattern)
  - a sitemap skill URL that is not linked from crawlable HTML on /, /matrix/, /works-in/ or /best/
Usage: python3 review/check_built_site.py [_site]"""
import re, sys, glob, os, json, html as htmlmod
root = sys.argv[1] if len(sys.argv) > 1 else "_site"
STRIP = re.compile(r"<(script|style|code|pre)\b.*?</\1>|<!--.*?-->", re.S | re.I)
LEAK = re.compile(r"\{#|#\}|\{%|%\}|\{\{|\}\}")
CARD = re.compile(r'<section class="[^"]*\bnlcard\b[^"]*"[^>]*>(.*?)</section>', re.S)
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
DESC = re.compile(r'<meta name="description" content="([^"]*)"', re.I)
bad = []
files = glob.glob(os.path.join(root, "**", "*.html"), recursive=True)
for f in files:
    s = open(f, encoding="utf-8", errors="replace").read()
    vis = re.sub(r"<[^>]*>", " ", STRIP.sub("", s))  # visible text only (attribute JSON is not shown)
    for m in LEAK.finditer(vis):
        bad.append(f"{f}: leaked template syntax near: {vis[max(0, m.start() - 40):m.end() + 40]!r}")
        break
    for ld in LD.findall(s):
        try:
            json.loads(ld)
        except ValueError as e:
            bad.append(f"{f}: invalid JSON-LD ({e})")
    dm = DESC.search(s)
    if not dm:
        bad.append(f"{f}: missing meta description")
    else:
        d = htmlmod.unescape(dm.group(1)).strip()
        if not (120 <= len(d) <= 155):
            bad.append(f"{f}: meta description length {len(d)} is outside 120-155")
    for c in CARD.findall(s):
        h = re.search(r"<h2[^>]*>(.*?)</h2>", c, re.S); p = re.search(r"<p[^>]*>(.*?)</p>", c, re.S)
        for label, m in (("heading", h), ("subtext", p)):
            t = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else ""
            if label == "heading" and not t or t.lower() in ("true", "false", "undefined", "null"):
                bad.append(f"{f}: newsletter card {label} is {t!r}")
        if 'data-bhform="' not in c:
            bad.append(f"{f}: newsletter card has no Beehiiv form (div.bhf[data-bhform])")

sitemap = os.path.join(root, "sitemap.xml")
if os.path.isfile(sitemap):
    xml = open(sitemap, encoding="utf-8").read()
    skill_mods = re.findall(r"<loc>[^<]*/skills/[^<]+</loc>\s*(?:<lastmod>([^<]*)</lastmod>)?", xml)
    dated = [m for m in skill_mods if m]
    if dated and len(set(dated)) == 1 and len(dated) > 20:
        bad.append(f"{sitemap}: all {len(dated)} skill lastmod values are {dated[0]} (nightly stamp)")
    skill_urls = re.findall(r"<loc>([^<]*/skills/[^<]+)</loc>", xml)
    hrefs = set()
    for dirpath, _, names in os.walk(root):
        rel = os.path.relpath(dirpath, root).replace("\\", "/")
        if rel == ".":
            pages = [n for n in names if n == "index.html"]
        elif rel.split("/")[0] in ("matrix", "works-in", "best"):
            pages = [n for n in names if n.endswith(".html")]
        else:
            continue
        for n in pages:
            html = open(os.path.join(dirpath, n), encoding="utf-8", errors="replace").read()
            hrefs.update(re.findall(r'href="(/skills/[^"]+/)"', html))
    missing = []
    for u in skill_urls:
        path = "/skills/" + u.split("/skills/", 1)[1]
        if path not in hrefs:
            missing.append(path)
    if missing:
        bad.append(f"{sitemap}: {len(missing)} skill URLs lack a crawlable <a href> from /, /matrix/, /works-in/ or /best/ (e.g. {missing[0]})")

print(f"checked {len(files)} pages: {len(bad)} problem(s)")
for b in bad[:50]: print("  " + b)
sys.exit(1 if bad else 0)
