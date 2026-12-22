#!/usr/bin/env python3
"""No-LLM, publishable SkillMaxx Weekly issue for one week. Free, offline, stdlib only, no secrets, never sends.

Writes src/newsletter/issue-N.md (same front matter and layout as issues 1-3, permalink /newsletter/issue-N/,
tags: issues) from committed repo data only: src/_data/weeks.json (weekly scorecard), src/_data/reports.json
(nightly reports) and the auto blog posts in src/blog/. Run on Sundays by testing/publish_nightly.sh in the
same auto-merged data PR as that night's report (Mondays it re-runs for the Sunday as an idempotent catch-up).

Rules:
  * One issue per week. The week is the Mon-Sun week containing DATE. If any src/newsletter/issue-*.md already
    has an issueDate (or week:) in that week, nothing is written. An existing issue-N.md is never overwritten.
  * N = highest existing issue-N.md + 1 (*.draft.md files are ignored).
  * The page must be clean copy: the generator refuses to write if it finds placeholder text (TODO, DRAFT,
    HTML comments, None/nan/undefined, "?"-only fields) or the week has no runs.
  * The email send stays held (growth/routines/NEWSLETTER-SEND.md). This script never touches Beehiiv.
Optional Grok polish may edit the published file afterwards; the auto copy is already publishable.

Usage: python3 growth/scripts/newsletter_auto.py [YYYY-MM-DD] [--radar-json PATH] [--dry-run] [--print]
Exit 0 = written or skipped (already published / nothing to publish); 1 = refused (placeholder check failed)."""
import glob, html, json, os, re, sys
from datetime import date, timedelta

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = "https://skillmaxx.gilventures.ai"
AG = {"claude_code": "Claude Code", "codex": "Codex", "grok_build": "Grok Build", "cursor": "Cursor", "pi": "Pi"}
BANNER = "/assets/newsletter/skillmaxx-banner-1200x300.png"
FOOTER = """## 🙏 Tell us

1. **One tool you want tested** before you install it.
2. **Did we get your tool wrong?** Send the link and we'll rerun it and fix the page.

I read every reply.

---

**Sponsor:** This spot is open. Founding rate: **$19 for 1 issue** (or **$59/mo for 4 issues**, about $15 each). Placements are always labeled; see [skillmaxx.gilventures.ai/advertise/](/advertise/)

Built a skill? We'll run it through all five agents: [skillmaxx.gilventures.ai/submit/](/submit/)

</div>
{% include "nlembed.njk" %}
"""
# Anything that would mean the page is not finished copy.
PLACEHOLDER = re.compile(r"<!--|TODO|TBD|FIXME|\bDRAFT\b|\bNone\b|\bnan\b|\bundefined\b|\bnull\b|\{\{|\}\}|lorem|XXX|\?\?|week \?", re.I)


def rd_json(rel, default):
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def fmt(s, year=False):
    x = date.fromisoformat(s) if isinstance(s, str) else s
    return f"{x.strftime('%b')} {x.day}" + (f", {x.year}" if year else "")


def week_bounds(d):
    mon = d - timedelta(days=d.isoweekday() - 1)
    return mon, mon + timedelta(days=6)


def front(path):
    try:
        txt = open(path, encoding="utf-8").read()
    except OSError:
        return {}
    m = re.match(r"---\n(.*?)\n---", txt, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        k, _, v = line.partition(":")
        out[k.strip()] = v.strip().strip('"')
    return out


def issues(root=None):
    """{N: path} for published issues (issue-N.md only, never *.draft.md)."""
    out = {}
    for p in glob.glob(os.path.join(root or ROOT, "src/newsletter/issue-*.md")):
        m = re.match(r"issue-(\d+)\.md$", os.path.basename(p))
        if m:
            out[int(m.group(1))] = p
    return out


def issue_for_week(d, root=None):
    """(N, path) of an already published issue dated in d's Mon-Sun week (or tagged with its week), else None."""
    mon, sun = week_bounds(d)
    key = f"{d.isocalendar()[0]}-{d.isocalendar()[1]:02d}"
    for n, p in sorted(issues(root).items()):
        fm = front(p)
        try:
            idate = date.fromisoformat(fm.get("issueDate", "")[:10])
        except ValueError:
            idate = None
        if fm.get("week") == key or (idate and mon <= idate <= sun):
            return n, p
    return None


def next_issue_no(root=None):
    nums = issues(root)
    return max(nums) + 1 if nums else 1


def clean(name):
    """Safe text for a markdown link label inside a template-processed .md page."""
    return re.sub(r"[\[\]{}<>|*_`]", "", str(name)).strip() or "unnamed add-on"


def link(i):
    return f"[{clean(i['name'])}](/skills/{i['slug']}/)"


def names(lst, k=5):
    return ", ".join(link(x) for x in (lst or [])[:k])



def mentions_for_issue(n):
    """Independent, unsponsored mentions scheduled for this issue only (growth/newsletter/mentions.json)."""
    doc = rd_json("growth/newsletter/mentions.json", [])
    items = doc.get("mentions") if isinstance(doc, dict) else doc
    out = []
    seen = set()
    for it in items or []:
        if not isinstance(it, dict):
            continue
        issues = it.get("issues") if isinstance(it.get("issues"), list) else []
        if it.get("issue") is not None:
            issues = list(issues) + [it.get("issue")]
        issues = {int(x) for x in issues if str(x).isdigit() or isinstance(x, int)}
        if n not in issues:
            continue
        mid = str(it.get("id") or it.get("section_title") or len(out))
        if mid in seen:
            continue
        title = clean(it.get("section_title") or it.get("title") or "Independent mention")
        body = str(it.get("body") or it.get("body_md") or "").strip()
        disc = str(it.get("disclaimer") or "Not tested by SkillMaxx; independent mention, not sponsored.").strip()
        if not body or PLACEHOLDER.search(body) or PLACEHOLDER.search(title) or PLACEHOLDER.search(disc):
            continue
        seen.add(mid)
        out.append((title, body, disc))
    return out



def _https_url_ok(url):
    """True for a plain https URL with no whitespace, quotes, angle brackets or closing parenthesis."""
    bad = set(" \t\r\n)" + chr(34) + "<>")
    return url.startswith("https://") and len(url) > 8 and not (set(url) & bad)


def sponsor_slot_for_issue(n, d):
    """Paid, labeled newsletter sponsor slot booked for this issue (growth/newsletter/sponsor-slots.json), else None.
    A slot matches when its "issue" equals n, or its "week" equals the ISO week key of d, or its "dates"
    equals d or d + 1 day (the issue is dated Sunday and goes out the next day)."""
    doc = rd_json("growth/newsletter/sponsor-slots.json", {})
    slots = doc.get("slots") if isinstance(doc, dict) else doc
    mon, sun = week_bounds(d)
    key = f"{d.isocalendar()[0]}-{d.isocalendar()[1]:02d}"
    for it in slots or []:
        if not isinstance(it, dict):
            continue
        hit = str(it.get("issue", "")) == str(n) or it.get("week") == key
        for ds in it.get("dates") or []:
            try:
                dd = date.fromisoformat(str(ds)[:10])
            except ValueError:
                continue
            if dd in (d, d + timedelta(days=1)):
                hit = True
        if not hit:
            continue
        name = clean(it.get("sponsor") or "")
        copy = str(it.get("copy") or "").strip()
        url = str(it.get("url") or "").strip()
        if not name or not copy or not _https_url_ok(url):
            continue
        if PLACEHOLDER.search(copy) or PLACEHOLDER.search(name):
            continue
        label = clean(it.get("label") or "Sponsor")
        cta = clean(it.get("cta") or f"Visit {clean(it.get('link_text') or name)}")
        badge = clean(it.get("badge") or "")
        logo = str(it.get("logo") or "").strip()
        brand = str(it.get("brand_color") or "").strip()
        listing = str(it.get("listing_url") or "").strip()
        graphic = str(it.get("graphic") or "").strip()
        graphic_alt = clean(it.get("graphic_alt") or (name + " sponsor spotlight"))
        e = html.escape
        if logo and not re.match(r"^/assets/[A-Za-z0-9_./-]+\.(svg|png|webp)$", logo):
            logo = ""
        if graphic and not re.match(r"^/assets/[A-Za-z0-9_./-]+\.(svg|png|webp)$", graphic):
            graphic = ""
        if listing and not re.match(r"^/skills/[a-z0-9-]+/$", listing):
            listing = ""
        if brand and not re.match(r"^#[0-9A-Fa-f]{6}$", brand):
            brand = ""
        cls = "nlsponsor" + (" nlsponsor-branded" if (logo or brand) else "")
        style = f' style="--sb:{brand}"' if brand else ""
        badges = '<span class="nlsponsor-kicker">' + e(label) + '</span>'
        if badge:
            badges += '<span class="nlsponsor-badge">' + e(badge) + '</span>'
        head = '<div class="nlsponsor-top">'
        if logo:
            head += '<span class="nlsponsor-logo"><img src="' + e(logo) + '" alt="' + e(name) + ' logo" width="44" height="44" loading="lazy"></span>'
        head += '<span class="nlsponsor-badges">' + badges + '</span></div>'
        art = ""
        if graphic:
            art = ('<figure class="nlsponsor-art"><img src="' + e(graphic) + '" alt="' + e(graphic_alt)
                   + '" width="1200" height="675" loading="lazy" decoding="async"></figure>' + chr(10))
        links = ""
        if listing:
            links = ('<p class="nlsponsor-links"><a href="' + e(listing) + '">' + e(name)
                     + ' listing</a> · paid placements never change test results.</p>' + chr(10))
        return ('<aside class="' + cls + '" aria-label="' + e(label) + '"' + style + '>' + chr(10)
                + head + chr(10)
                + '<p class="nlsponsor-name">' + e(name) + '</p>' + chr(10)
                + '<p class="nlsponsor-copy">' + e(copy) + '</p>' + chr(10)
                + art
                + links
                + '<div class="nlsponsor-foot"><p class="nlsponsor-cta"><a href="' + e(url) + '" rel="noopener sponsored">' + e(cta) + ' <span aria-hidden="true">&#8594;</span></a></p>'
                + '<span class="nlsponsor-domain">' + e(clean(it.get("link_text") or name)) + '</span></div>' + chr(10)
                + '</aside>')
    return None


def _sponsor_line(skel, slot=None):
    if slot:
        return slot
    sponsor_extra = str(skel.get("sponsor_note") or "").strip()
    return "**Sponsor:** This spot is open. Founding rate: **$19 for 1 issue** (or **$59/mo for 4 issues**, about $15 each). Placements are always labeled; see [skillmaxx.gilventures.ai/advertise/](/advertise/)" + (f" {sponsor_extra}" if sponsor_extra else "")


def skeleton_for_issue(n):
    """Optional planned issue skeleton (growth/newsletter/skeletons/issue-N.json)."""
    doc = rd_json(f"growth/newsletter/skeletons/issue-{n}.json", None)
    return doc if isinstance(doc, dict) else {}


def _live_spotlight_stats(lastd, skel):
    """Compute a concise live-data line from testing/results/<lastd>.json when requested by the skeleton."""
    sp = skel.get("spotlight") or {}
    if not (sp.get("include_mcp_stats") or sp.get("include_type_stats")):
        return ""
    res = (rd_json(f"testing/results/{lastd}.json", {}) or {}).get("results") or []
    items = (rd_json("data/skills.json", {}) or {}).get("items") or []
    if not res or not items:
        return ""
    types = {x["slug"]: x.get("type") for x in items}
    if sp.get("include_mcp_stats"):
        by_slug = {}
        for x in res:
            if types.get(x["slug"]) in ("mcp-server", "npm-mcp-package"):
                by_slug.setdefault(x["slug"], {})[x["agent"]] = (x["status"] == "pass")
        all5 = sum(1 for v in by_slug.values() if len(v) == 5 and all(v.values()))
        if by_slug:
            return f"**This week's receipt ({fmt(lastd)}):** {all5} of {len(by_slug)} tested MCP servers connected cleanly in all 5 coding agents."
    if sp.get("include_type_stats"):
        agg = {}
        labels = {"plugin": "Plugins", "mcp-server": "Reference MCP", "npm-mcp-package": "npm MCP", "skill": "Agent Skills"}
        for x in res:
            lb = labels.get(types.get(x["slug"]))
            if not lb:
                continue
            p_, n_ = agg.get(lb, (0, 0))
            agg[lb] = (p_ + (x["status"] == "pass"), n_ + 1)
        if agg:
            parts = [f"{lb} {p_}/{n_} ({round(100 * p_ / n_, 1)}%)" for lb, (p_, n_) in agg.items() if n_]
            return f"**This week by format ({fmt(lastd)}):** " + " · ".join(parts) + "."
    return ""


def _render_footer(skel, slot=None):
    prompts = [str(x).strip() for x in (skel.get("tell_us_prompts") or []) if str(x).strip()]
    sponsor_extra = str(skel.get("sponsor_note") or "").strip()
    if not prompts and not sponsor_extra and not slot:
        return FOOTER
    if not prompts:
        prompts = [
            "**One tool you want tested** before you install it.",
            "**Did we get your tool wrong?** Send the link and we'll rerun it and fix the page.",
        ]
    lines = ["## 🙏 Tell us", ""]
    for idx, q in enumerate(prompts, 1):
        lines.append(f"{idx}. {q}")
    lines += [
        "",
        "I read every reply.",
        "",
        "---",
        "",
        _sponsor_line(skel, slot),
        "",
        "Built a skill? We'll run it through all five agents: [skillmaxx.gilventures.ai/submit/](/submit/)",
        "",
        "</div>",
        '{% include "nlembed.njk" %}',
        "",
    ]
    return "\n".join(lines)


def tip(wk, rep):
    """One practical tip picked by rule from this week's data (no LLM)."""
    if wk.get("version_changes"):
        return ("**Pin your agent version when something matters.** Agent versions changed during this week's runs. "
                "If an install breaks right after your agent auto-updates, check the agent's changelog before you blame the add-on.")
    if wk.get("flaky_n"):
        return (f"**Retry once before you give up on an install.** {wk['flaky_n']} add-ons passed on some nights and failed on others "
                "this week, usually because of a slow download or a network timeout, not a real bug. "
                "Here's how we tell the two apart: [flaky vs broken installs](/guides/flaky-vs-broken/).")
    if (rep or {}).get("needs_key"):
        return (f"**A failed install is not always a broken add-on.** {rep['needs_key']} installs on {fmt(rep['date'])} only failed because "
                "our sandbox has no API keys. Add the key the README asks for and they're likely to work for you. "
                "Each skill page says when that's the case.")
    return ("**Check the report before you install.** Every add-on page shows the last 10 nightly results per agent, "
            "so you can see in a few seconds if something works in your agent today: [skillmaxx.gilventures.ai/reports/latest/](/reports/latest/)")


def build(d, root=None, radar=None):
    """(N, text, slug_info) for the week containing d, or (None, reason, None) when nothing should be published."""
    global ROOT
    if root:
        ROOT = root
    mon, sun = week_bounds(d)
    key = f"{d.isocalendar()[0]}-{d.isocalendar()[1]:02d}"
    weeks = rd_json("src/_data/weeks.json", []) or []
    wk = next((w for w in weeks if w.get("key") == key), None)
    if not wk or not wk.get("runs") or not wk.get("trend"):
        return None, f"week {key} has no runs in src/_data/weeks.json", None
    reps = sorted([r for r in rd_json("src/_data/reports.json", []) or [] if r.get("date") and mon.isoformat() <= r["date"] <= d.isoformat()],
                  key=lambda r: r["date"])
    rep = reps[-1] if reps else {}
    trend = [t for t in wk["trend"] if t.get("date", "") <= d.isoformat()] or wk["trend"]
    last = trend[-1]
    p, tot, tested = last["pass"], last["total"], last.get("tested") or last["total"]
    rate = round(100 * p / tested, 1) if tested else 0
    n = next_issue_no()
    first, lastd = trend[0]["date"], last["date"]
    span = f"{fmt(first)} to {fmt(lastd)}" if first != lastd else fmt(lastd)
    runs = len(trend)
    title = f"SkillMaxx #{n}: {p:,} of {tot:,} agent add-on installs passed"
    desc = (f"Issue #{n} of SkillMaxx Weekly: {p:,} of {tot:,} installs of skills, plugins and MCP servers passed on {fmt(lastd, True)}. "
            f"{wk.get('fixed_n', 0)} fixed, {wk.get('broke_n', 0)} broke, {wk.get('flaky_n', 0)} flaky.")
    if len(desc) < 120:
        desc = desc + " Nightly SkillMaxx install-test results."
    if len(desc) > 155:
        desc = desc[:155].rsplit(" ", 1)[0]
    jl = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": title, "datePublished": d.isoformat(),
                     "author": {"@type": "Organization", "name": "SkillMaxx"}, "publisher": {"@type": "Organization", "name": "SkillMaxx"},
                     "image": f"{SITE}{BANNER}"})
    L = ["---", "layout: base.njk", f"title: {json.dumps(title)}", f"desc: {json.dumps(desc)}",
         f"permalink: /newsletter/issue-{n}/", "ogType: article", f"issue: {n}", f'issueDate: "{d.isoformat()}"',
         f"date: {d.isoformat()}", "tags: issues", f'week: "{key}"', f"jsonld: {jl}", "---",
         '<div class="wrap prose nlissue">',
         f'<p class="crumbs"><a href="/">SkillMaxx</a> / <a href="/newsletter/">Newsletter</a> / Issue #{n}</p>',
         f'<h1 class="ph">{html.escape(title)}</h1>',
         f'<p class="lead">{p:,} of {tot:,} installs passed on {fmt(lastd)}. <span class="muted">Test data from {span}, {sun.year}.</span></p>', "",
         f"![SkillMaxx]({BANNER})", "", "## hey, Brandon here 👋", ""]
    skel = skeleton_for_issue(n)
    opener_note = str(skel.get("opener_note") or "").strip()
    if opener_note and not PLACEHOLDER.search(opener_note):
        L += [opener_note, ""]
    # Story paragraph, all from the scorecard.
    prev = next((w for w in weeks if w.get("end", "") < mon.isoformat() and w.get("trend")), None)
    move = ""
    if prev:
        pt = prev["trend"][-1]
        prate = round(100 * pt["pass"] / (pt.get("tested") or pt["total"]), 1) if (pt.get("tested") or pt["total"]) else 0
        diff = round(rate - prate, 1)
        verb = "up" if diff > 0 else "down" if diff < 0 else "flat"
        move = (f" That's {verb} from {prate}% on {fmt(pt['date'])}" + (f" ({abs(diff)} points)." if diff else ".")
                if not wk.get("baseline_start") else " We started a new test baseline this week, so we don't compare it with earlier weeks.")
    L += [f"This week we ran {runs} nightly install test{'s' if runs != 1 else ''} ({span}) of agent skills, plugins and MCP servers "
          f"in Claude Code, Codex, Grok Build, Cursor and Pi. On the latest night, {rate}% of the installs we can judge without an API key passed.{move}", "",
          f"**{wk.get('fixed_n', 0)}** install{'s' if wk.get('fixed_n', 0) != 1 else ''} started working, **{wk.get('broke_n', 0)}** broke "
          f"(failed two nights running) and **{wk.get('flaky_n', 0)}** add-on{'s' if wk.get('flaky_n', 0) != 1 else ''} flipped between pass and fail.", ""]
    if wk.get("no_valid_run"):
        L += [f"We skipped {', '.join(fmt(x) for x in wk['no_valid_run'])} on purpose: a problem in our own test setup made those nights "
              "untrustworthy, so they're marked \"no valid run\" on the [reports page](/reports/). No numbers beat wrong numbers.", ""]
    vc = wk.get("version_changes") or []
    if vc:
        L += ["Agent updates this week: " + "; ".join(
            f"{AG.get(v.get('agent'), v.get('agent'))} {clean(v.get('from', ''))} → {clean(v.get('to', ''))} ({fmt(v['date'])})" for v in vc if v.get("date"))
              + ". When an agent updates, some changes can come from the agent, not the add-on.", ""]
    L += ["This issue is put together automatically from our nightly test logs, and every number links to the report it came from.", "",
          f"## 📊 This week's numbers ({fmt(lastd)})", "",
          f"**{p:,} of {tot:,} installs passed** ({rate}% of the {tested:,} we can judge without an API key).", ""]
    if len(trend) > 1:
        L += ["Night by night: " + " · ".join(f"{fmt(t['date'])} {t['pass']:,}/{t['total']:,}" for t in trend) + ".", ""]
    by = rep.get("by") or {}
    if by and rep.get("date") == lastd:
        rows = []
        for k, v in by.items():
            judge = (v.get("total") or 0) - (v.get("needs_key") or 0)
            if judge > 0:
                rows.append((v.get("pass", 0) / judge, AG.get(k, k), v.get("pass", 0), judge))
        rows.sort(reverse=True)
        nk = sorted({v.get("needs_key") or 0 for v in by.values()})
        L += [f"**By agent on {fmt(lastd)}** (installs we can judge without an API key" + (f"; {nk[0]} per agent need a key" if len(nk) == 1 and nk[0] else "") + "):", "",
              "| Agent | Passed | Rate |", "|---|---|---|"] + [f"| {nm} | {ps} / {j} | {r * 100:.1f}% |" for r, nm, ps, j in rows] + [""]
    elif wk.get("ranking"):
        L += [f"**By agent, all {runs} nights summed** (installs we can judge without an API key):", "", "| Agent | Passed | Rate |", "|---|---|---|"]
        L += [f"| {r['name']} | {r['pass']} / {r['tested']} | {r['rate']}% |" for r in wk["ranking"]] + [""]
    so = wk.get("standout") or {}
    if so.get("slug"):
        k = len(so.get("agents") or [])
        L += [f"**Standout:** {link(so)} installed clean in {'all 5' if k == 5 else f'{k} of 5'} agents this week with no flakes."
              + (f" {clean(so['desc']).rstrip('.')}." if so.get("desc") else ""), ""]
    parts = []
    for label, kk in (("Fixed", "fixed"), ("Broke", "broke"), ("Flaky", "flaky")):
        if wk.get(kk):
            n_val = wk.get(f"{kk}_n", len(wk[kk]))
            if kk == "flaky":
                more = n_val - min(5, len(wk[kk]))
                suffix = f" and {more} more" if more > 0 else ""
            else:
                suffix = f" ({n_val} install{'s' if n_val != 1 else ''} total)" if n_val > min(5, len(wk[kk])) else ""
            parts.append(f"**{label}:** {names(wk[kk])}{suffix}.")
    L += (parts and [" ".join(parts), ""]) or ["Nothing got fixed or broke this week.", ""]
    links = [f"Full report: [skillmaxx.gilventures.ai/reports/{lastd}/](/reports/{lastd}/)",
             f"Week chart: [skillmaxx.gilventures.ai/reports/week/{key}/](/reports/week/{key}/)",
             "Is your tool safe today? [skillmaxx.gilventures.ai/reports/latest/](/reports/latest/)"]
    L += [" · ".join(links), ""]
    blog = []
    if os.path.exists(os.path.join(ROOT, f"src/blog/midweek-{key}.njk")):
        t = front(os.path.join(ROOT, f"src/blog/midweek-{key}.njk")).get("title", "Mid-week check")
        blog.append(f"- Wednesday: [{clean(t)}](/blog/midweek-{key}/)")
    if os.path.exists(os.path.join(ROOT, f"src/blog/week-{key}.njk")):
        t = front(os.path.join(ROOT, f"src/blog/week-{key}.njk")).get("title", "This week's data write-up")
        blog.append(f"- Sunday: [{clean(t)}](/blog/week-{key}/)")
    if blog:
        L += ["## 📝 On the blog", ""] + blog + [""]
    sp = skel.get("spotlight") or {}
    if sp.get("heading") and sp.get("body"):
        sh, sb = str(sp["heading"]).strip(), str(sp["body"]).strip()
        if not PLACEHOLDER.search(sh) and not PLACEHOLDER.search(sb):
            L += [sh, "", sb, ""]
            stat_line = _live_spotlight_stats(lastd, skel)
            if stat_line and not PLACEHOLDER.search(stat_line):
                L += [stat_line, ""]
    radar_lines = []
    for item in (radar or []):
        if not isinstance(item, dict):
            continue
        t = clean(item.get("title") or "")
        u = str(item.get("url") or item.get("hn") or "").strip()
        if not t or not u.startswith(("http://", "https://")) or PLACEHOLDER.search(t) or PLACEHOLDER.search(u):
            continue
        pts = int(item.get("points") or 0)
        hn = str(item.get("hn") or "").strip()
        extra = f" ({pts} pts" + (f", [HN]({hn})" if hn and hn != u and not PLACEHOLDER.search(hn) else "") + ")" if pts else ""
        radar_lines.append(f"- [{t}]({u}){extra}")
        if len(radar_lines) >= 4:
            break
    if radar_lines:
        L += ["## 👀 On our radar (not tested by us yet)", ""] + radar_lines + ["", "Want one of these in the nightly run? Reply with the name.", ""]
    for title, body, disc in mentions_for_issue(n):
        L += [f"## {title}", "", body, "", f"*{disc}*", ""]
    ev = skel.get("evergreen_section") or {}
    if ev.get("heading") and ev.get("body"):
        eh, eb = str(ev["heading"]).strip(), str(ev["body"]).strip()
        if not PLACEHOLDER.search(eh) and not PLACEHOLDER.search(eb):
            L += [eh, "", eb, ""]
    L += ["## 🔧 Tip of the week", "", tip(wk, rep), "", _render_footer(skel, sponsor_slot_for_issue(n, d))]
    return n, "\n".join(L), key


def problems(text):
    body = text.split("\n---\n", 1)[-1]
    return sorted({m.group(0) for m in PLACEHOLDER.finditer(body)})


def main(argv):
    radar_path = None
    pos = []
    i = 0
    while i < len(argv):
        if argv[i] == "--radar-json" and i + 1 < len(argv):
            radar_path = argv[i + 1]
            i += 2
            continue
        if not argv[i].startswith("-"):
            pos.append(argv[i])
        i += 1
    day = pos[0] if pos else None
    d = date.fromisoformat(day) if day else date.today()
    have = issue_for_week(d)
    if have:
        print(f"newsletter: issue #{have[0]} already covers the week of {d} ({os.path.relpath(have[1], ROOT)}); nothing written")
        return 0
    radar = rd_json(os.path.relpath(radar_path, ROOT), []) if radar_path and os.path.exists(radar_path) else []
    if radar_path and os.path.isabs(radar_path) and os.path.exists(radar_path):
        try:
            radar = json.load(open(radar_path, encoding="utf-8"))
        except (OSError, ValueError):
            radar = []
    n, text, key = build(d, radar=radar)
    if n is None:
        print(f"newsletter: skipped: {text}")
        return 0
    bad = problems(text)
    if bad:
        print(f"newsletter: REFUSED issue #{n}: placeholder text {bad}")
        return 1
    out = os.path.join(ROOT, "src/newsletter", f"issue-{n}.md")
    if os.path.exists(out):  # never overwrite (next_issue_no makes this impossible, belt and braces)
        print(f"newsletter: {out} exists; nothing written")
        return 0
    if "--print" in argv:
        print(text)
    if "--dry-run" in argv:
        print(f"newsletter: dry run, would write src/newsletter/issue-{n}.md (week {key})")
        return 0
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"newsletter: wrote src/newsletter/issue-{n}.md (week {key}) -> /newsletter/issue-{n}/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
