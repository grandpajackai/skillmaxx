#!/usr/bin/env python3
"""IndexNow ping for SkillMaxx (stdlib only, no key to protect: the IndexNow key is public by design).

Run by testing/publish_nightly.sh on the Mac right after the nightly report is live. It reads the live
sitemap.xml, compares each URL's <lastmod> with what we last submitted ($STATE/indexnow-sent.json) and
sends only new or changed URLs to the shared IndexNow endpoint (Bing, Yandex, Seznam, Naver and others
pick them up; Google does not use IndexNow, it reads the sitemap).

Never fails the nightly: any problem prints a line and exits 0 unless --strict is given.
Usage: python3 testing/indexnow_ping.py [--site URL] [--state DIR] [--dry-run] [--all] [--strict]
"""
import argparse, json, os, re, sys, urllib.request, urllib.error

KEYFILE_RE = re.compile(r"^[0-9a-f]{32}\.txt$")
ENDPOINT = "https://api.indexnow.org/indexnow"
MAX_URLS = 10000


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
    return dict(re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]*)</lastmod>", xml))


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "skillmaxx-indexnow/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def changed(current, sent, everything=False):
    return [u for u, lm in current.items() if everything or sent.get(u) != lm]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=os.environ.get("SKILLMAXX_SITE", "https://skillmaxx.gilventures.ai"))
    ap.add_argument("--state", default=os.environ.get("SKILLMAXX_STATE", os.path.expanduser("~/.local/share/skillmaxx")))
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--all", action="store_true", help="submit every sitemap URL, ignoring saved state")
    ap.add_argument("--strict", action="store_true")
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
        todo = changed(cur, sent, a.all)[:MAX_URLS]
        if not todo:
            print("indexnow: nothing new or changed"); return 0
        if a.dry_run:
            print(f"indexnow: dry run, would submit {len(todo)} of {len(cur)} URLs, e.g. {todo[:3]}"); return 0
        body = json.dumps({"host": host, "key": key, "keyLocation": key_url, "urlList": todo}).encode()
        req = urllib.request.Request(ENDPOINT, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code
        if code in (200, 202):
            sent.update({u: cur[u] for u in todo})
            sent = {u: lm for u, lm in sent.items() if u in cur}
            os.makedirs(a.state, exist_ok=True)
            json.dump(sent, open(sp, "w"))
            print(f"indexnow: submitted {len(todo)} URLs (HTTP {code})")
            return 0
        print(f"indexnow: endpoint answered HTTP {code}; state not updated, will retry next night")
        return 1 if a.strict else 0
    except Exception as e:
        print(f"indexnow: {type(e).__name__}: {e}")
        return 1 if a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
