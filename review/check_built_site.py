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
  - a /skills/<slug>/ page whose SoftwareApplication or BreadcrumbList JSON-LD names or URLs
    belong to a different skill (Eleventy pagination used to reuse the first skill's nested
    BreadcrumbList on every later page)
Usage: python3 review/check_built_site.py [_site]"""
import re, sys, glob, os, json, html as htmlmod
root = sys.argv[1] if len(sys.argv) > 1 else "_site"
STRIP = re.compile(r"<(script|style|code|pre)\b.*?</\1>|<!--.*?-->", re.S | re.I)
LEAK = re.compile(r"\{#|#\}|\{%|%\}|\{\{|\}\}")
CARD = re.compile(r'<section class="[^"]*\bnlcard\b[^"]*"[^>]*>(.*?)</section>', re.S)
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
DESC = re.compile(r'<meta name="description" content="([^"]*)"', re.I)
SKILL_PAGE = re.compile(r"(?:^|/)skills/([^/]+)/index\.html$")
CANON = re.compile(r'<link rel="canonical" href="([^"]+)"', re.I)
CRUMBS = re.compile(r'<p class="crumbs">(.*?)</p>', re.S)
CRUMB_SKILLS = re.compile(r'<a href="([^"]+)">([^<]*)</a>\s*/\s*<a href="([^"]+)">([^<]*)</a>\s*/\s*(.*)$', re.S)

def visible_text(fragment):
    return htmlmod.unescape(re.sub(r"<[^>]+>", "", fragment or "")).strip()

def skill_jsonld_problems(path, html):
    """Return problems if this skill page's SoftwareApplication / BreadcrumbList JSON-LD is not about this skill."""
    rel = path.replace("\\", "/")
    m = SKILL_PAGE.search(rel)
    if not m:
        return []
    slug = m.group(1)
    problems = []
    canon = CANON.search(html)
    canon_url = htmlmod.unescape(canon.group(1)).strip() if canon else ""
    crumbs = CRUMBS.search(html)
    skill_name = ""
    if crumbs:
        cm = CRUMB_SKILLS.search(crumbs.group(1).strip())
        if cm:
            skill_name = visible_text(cm.group(5))
    if not skill_name:
        h1 = re.search(r"<h1>(.*?)</h1>", html, re.S)
        skill_name = visible_text(h1.group(1) if h1 else "")
    blocks = []
    for raw in LD.findall(html):
        try:
            blocks.append(json.loads(raw))
        except ValueError:
            continue
    apps = [b for b in blocks if isinstance(b, dict) and b.get("@type") == "SoftwareApplication"]
    crumbs_ld = [b for b in blocks if isinstance(b, dict) and b.get("@type") == "BreadcrumbList"]
    expect_path = f"/skills/{slug}/"
    if len(apps) != 1:
        problems.append(f"{path}: expected 1 SoftwareApplication JSON-LD block, found {len(apps)}")
    else:
        app = apps[0]
        app_url = str(app.get("url") or "")
        app_name = str(app.get("name") or "")
        if not app_url.endswith(expect_path) or (canon_url and app_url != canon_url):
            problems.append(f"{path}: SoftwareApplication url {app_url!r} does not match this skill ({canon_url or expect_path})")
        if skill_name and app_name != skill_name:
            problems.append(f"{path}: SoftwareApplication name {app_name!r} does not match this skill ({skill_name!r})")
    if len(crumbs_ld) != 1:
        problems.append(f"{path}: expected 1 BreadcrumbList JSON-LD block, found {len(crumbs_ld)}")
    else:
        items = crumbs_ld[0].get("itemListElement") or []
        if len(items) != 3:
            problems.append(f"{path}: BreadcrumbList has {len(items)} items, expected 3")
        else:
            first = items[0] if isinstance(items[0], dict) else {}
            last = items[2] if isinstance(items[2], dict) else {}
            mid = items[1] if isinstance(items[1], dict) else {}
            first_name = str(first.get("name") or "")
            first_url = str(first.get("item") or "")
            last_url = str(last.get("item") or "")
            last_name = str(last.get("name") or "")
            mid_name = str(mid.get("name") or "")
            mid_url = str(mid.get("item") or "")
            if first_name != "Home":
                problems.append(f"{path}: BreadcrumbList first name {first_name!r} is not Home")
            if canon_url and first_url and first_url.rstrip("/") != canon_url.split("/skills/")[0].rstrip("/"):
                problems.append(f"{path}: BreadcrumbList Home URL {first_url!r} does not match this site")
            if not last_url.endswith(expect_path) or (canon_url and last_url != canon_url):
                problems.append(f"{path}: BreadcrumbList final URL {last_url!r} does not match this skill ({canon_url or expect_path})")
            if skill_name and last_name != skill_name:
                problems.append(f"{path}: BreadcrumbList final name {last_name!r} does not match this skill ({skill_name!r})")
            if mid_name != "Skills":
                problems.append(f"{path}: BreadcrumbList second name {mid_name!r} is not Skills")
            if not mid_url.rstrip("/").endswith("/skills"):
                problems.append(f"{path}: BreadcrumbList Skills URL {mid_url!r} does not point at /skills/")
    return problems

bad = []
files = glob.glob(os.path.join(root, "**", "*.html"), recursive=True)
skill_pages = 0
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
    skill_issues = skill_jsonld_problems(f, s)
    if SKILL_PAGE.search(f.replace("\\", "/")):
        skill_pages += 1
    bad.extend(skill_issues)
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

print(f"checked {len(files)} pages ({skill_pages} skill pages): {len(bad)} problem(s)")
for b in bad[:50]: print("  " + b)
sys.exit(1 if bad else 0)
