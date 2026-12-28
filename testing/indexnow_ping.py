#!/usr/bin/env python3
"""IndexNow ping for SkillMaxx (stdlib only, no key to protect: the IndexNow key is public by design).

Run by testing/publish_nightly.sh on the Mac right after the nightly report is live. It reads the live
sitemap.xml, then submits only URLs that are new or whose fetched HTML hash changed since the last
successful ping ($STATE/indexnow-sent.json). lastmod is a cheap prefilter; the hash is the source of
truth so a nightly lastmod stamp cannot blast ~520 unchanged URLs. A cap keeps a sitewide template
tweak from submitting the whole catalog in one night; leftovers retry the next night.

Never fails the nightly: any problem prints a line and exits 0 unless --strict is given.
Usage: python3 testing/indexnow_ping.py [--site URL] [--state DIR] [--dry-run] [--all] [--strict] [--cap N]
"""
import argparse, hashlib, json, os, re, sys, urllib.request, urllib.error

KEYFILE_RE = re.compile(r"^[0-9a-f]{32}\.txt$")
ENDPOINT = "https://api.indexnow.org/indexnow"
MAX_URLS = 10000
DEFAULT_CAP = 100


def find_key(root):
    """The key is the name of the one 32-hex .txt file in src/root (its content must equal the name)."""
    d = os.path.join(root, "src", "root")
    for n in sorted(os.listdir(d)):
        if KEYFILE_RE.match(n):
            k = n[:-4]
            if open(os.path.join(d, n)).read().strip() == k:
                return k
    return None


def parse_sitemap(xml):
    """Return {url: lastmod or ''} for every <url> block. lastmod is optional."""
    out = {}
    for block in re.findall(r"<url>(.*?)</url>", xml, re.S):
        loc = re.search(r"<loc>([^<]+)</loc>", block)
        if not loc:
            continue
        lm = re.search(r"<lastmod>([^<]*)</lastmod>", block)
        out[loc.group(1)] = lm.group(1) if lm else ""
    return out


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "skillmaxx-indexnow/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def page_hash(html):
    return hashlib.sha256(html.encode("utf-8", "replace")).hexdigest()


def load_state(raw):
    """Accept the old {url: lastmod} map and the new {url: {lm, h}} map."""
    out = {}
    if not isinstance(raw, dict):
        return out
    for u, v in raw.items():
        if isinstance(v, dict):
            out[u] = {"lm": str(v.get("lm") or ""), "h": str(v.get("h") or "")}
        else:
            out[u] = {"lm": str(v or ""), "h": ""}
    return out


def dump_state(sent):
    return {u: {"lm": v.get("lm") or "", "h": v.get("h") or ""} for u, v in sent.items()}


def changed(current, sent, everything=False):
    """Backward-compatible lastmod diff used by older tests. Prefer select() for the nightly ping."""
    sent_lm = {}
    for u, v in (sent or {}).items():
        sent_lm[u] = v.get("lm") if isinstance(v, dict) else v
    return [u for u, lm in current.items() if everything or sent_lm.get(u) != lm]


def select(current, sent, fetch_html, everything=False, cap=DEFAULT_CAP):
    """Pick URLs to submit.

    Returns (todo, next_state, skipped_unchanged, deferred).
    next_state includes hash/lastmod updates for URLs that were inspected and found unchanged,
    plus submitted URLs. Deferred URLs keep their previous state so they retry.
    """
    sent = load_state(sent)
    inspected = dict(sent)
    new, modified = [], []
    for u, lm in current.items():
        prev = sent.get(u)
        if everything or prev is None:
            try:
                inspected[u] = {"lm": lm, "h": page_hash(fetch_html(u))}
            except Exception:
                inspected[u] = {"lm": lm, "h": ""}
            new.append(u)
            continue
        # Cheap skip: lastmod unchanged AND we already stored a content hash.
        if prev.get("lm") == lm and prev.get("h"):
            continue
        try:
            html = fetch_html(u)
            h = page_hash(html)
        except Exception:
            if prev.get("lm") != lm:
                modified.append(u)
            continue
        if prev.get("h") and prev["h"] == h:
            inspected[u] = {"lm": lm, "h": h}
            continue
        # First hash after the lastmod-only state file: if lastmod did not move, record
        # the hash and do not resubmit an unchanged URL.
        if not prev.get("h") and prev.get("lm") == lm:
            inspected[u] = {"lm": lm, "h": h}
            continue
        modified.append(u)
        inspected[u] = {"lm": lm, "h": h}
    todo = (new + modified)[: max(0, min(cap, MAX_URLS))]
    deferred = [u for u in (new + modified) if u not in todo]
    next_state = {}
    for u, lm in current.items():
        prev = inspected.get(u) or sent.get(u) or {"lm": "", "h": ""}
        if u in deferred:
            old = sent.get(u)
            if old:
                next_state[u] = {"lm": old.get("lm") or "", "h": old.get("h") or ""}
            continue
        next_state[u] = {"lm": lm, "h": prev.get("h") or ""}
    return todo, next_state, deferred


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=os.environ.get("SKILLMAXX_SITE", "https://skillmaxx.gilventures.ai"))
    ap.add_argument("--state", default=os.environ.get("SKILLMAXX_STATE", os.path.expanduser("~/.local/share/skillmaxx")))
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--all", action="store_true", help="submit every sitemap URL, ignoring saved state")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--cap", type=int, default=int(os.environ.get("SKILLMAXX_INDEXNOW_CAP", DEFAULT_CAP)))
    a = ap.parse_args(argv)
    site = a.site.rstrip("/")
    host = site.split("//", 1)[1]
    try:
        key = find_key(a.root)
        if not key:
            print("indexnow: no key file in src/root, skipping"); return 0
        key_url = f"{site}/{key}.txt"
        try:
            live = fetch(key_url).strip()
        except Exception as e:  # key not deployed yet (first night after merge)
            print(f"indexnow: key file not live yet at {key_url} ({e}), skipping tonight"); return 0
        if live != key:
            print("indexnow: live key file content does not match, skipping"); return 0
        cur = parse_sitemap(fetch(f"{site}/sitemap.xml"))
        if not cur:
            print("indexnow: empty sitemap, skipping"); return 0
        sp = os.path.join(a.state, "indexnow-sent.json")
        try:
            sent = json.load(open(sp))
        except Exception:
            sent = {}
        hashes = {}

        def fetch_html(u):
            html = fetch(u)
            hashes[u] = page_hash(html)
            return html

        todo, next_state, deferred = select(cur, sent, fetch_html, a.all, a.cap)
        if not todo:
            os.makedirs(a.state, exist_ok=True)
            json.dump(dump_state(next_state), open(sp, "w"))
            print("indexnow: nothing new or changed"); return 0
        if a.dry_run:
            extra = f", deferred {len(deferred)}" if deferred else ""
            print(f"indexnow: dry run, would submit {len(todo)} of {len(cur)} URLs{extra}, e.g. {todo[:3]}"); return 0
        body = json.dumps({"host": host, "key": key, "keyLocation": key_url, "urlList": todo}).encode()
        req = urllib.request.Request(ENDPOINT, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code
        if code in (200, 202):
            os.makedirs(a.state, exist_ok=True)
            json.dump(dump_state(next_state), open(sp, "w"))
            extra = f"; deferred {len(deferred)} over cap {a.cap}" if deferred else ""
            print(f"indexnow: submitted {len(todo)} URLs (HTTP {code}){extra}")
            return 0
        print(f"indexnow: endpoint answered HTTP {code}; state not updated, will retry next night")
        return 1 if a.strict else 0
    except Exception as e:
        print(f"indexnow: {type(e).__name__}: {e}")
        return 1 if a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
