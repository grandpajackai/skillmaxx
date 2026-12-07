#!/usr/bin/env python3
"""Weekly listing check (free, no LLM, no credentials). Reads growth/listings/TRACKER.csv, asks the public GitHub
API (unauthenticated; ~25 calls, well under the 60/hour limit) for every open GitHub PR row and reports state
changes and new maintainer activity. With --write it updates status, last_checked and maintainer_feedback in
TRACKER.csv. It never posts, comments, opens PRs or emails: a human or the weekly Grok routine reacts to the report.

Usage: python3 growth/listings/check_listings.py [--write] [--tracker PATH]
Exit 0 always (prints "CHANGES: n" so a wrapper can decide whether to open a data PR)."""
import argparse, csv, datetime, json, re, sys, urllib.request, urllib.error

PR = re.compile(r"https://github\.com/([^/]+/[^/]+)/pull/(\d+)")

def api(path):
    req = urllib.request.Request("https://api.github.com/" + path, headers={"User-Agent": "skillmaxx-listing-check", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--write", action="store_true")
    ap.add_argument("--tracker", default="growth/listings/TRACKER.csv"); a = ap.parse_args()
    rows = list(csv.DictReader(open(a.tracker, newline="")))
    today = datetime.date.today().isoformat(); changes = 0
    for r in rows:
        m = PR.match(r["url"])
        if not m or r["status"] not in ("open",): continue
        repo, n = m.groups()
        try:
            pr = api(f"repos/{repo}/pulls/{n}")
            comments = [c for c in api(f"repos/{repo}/issues/{n}/comments?per_page=100") if c["user"]["type"] != "Bot" and c["user"]["login"] != "skillmaxxai"]
            reviews = [x for x in api(f"repos/{repo}/pulls/{n}/reviews?per_page=100") if x["user"]["login"] != "skillmaxxai"]
        except urllib.error.HTTPError as e:
            print(f"{r['id']} {repo}#{n}: HTTP {e.code}, skipped"); continue
        new = r["status"]
        if pr.get("merged"): new = "merged"
        elif pr["state"] == "closed": new = "closed-by-maintainer"
        fb = ""
        if comments: fb = "comment by %s: %s" % (comments[-1]["user"]["login"], re.sub(r"\s+", " ", comments[-1]["body"])[:200])
        if reviews: fb = "review %s by %s: %s" % (reviews[-1]["state"], reviews[-1]["user"]["login"], re.sub(r"\s+", " ", reviews[-1]["body"] or "")[:200])
        flag = ""
        if new != r["status"]: flag = f"STATE {r['status']} -> {new}"
        elif fb and fb != r["maintainer_feedback"]: flag = "NEW FEEDBACK"
        if flag:
            changes += 1; print(f"{flag}: {r['id']} {repo}#{n} {r['url']}\n    {fb}")
            if new == "closed-by-maintainer" and not fb: fb = "closed without comment"
        if a.write:
            r["status"] = new; r["last_checked"] = today
            if fb: r["maintainer_feedback"] = fb
    if a.write:
        with open(a.tracker, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f"CHANGES: {changes}")

if __name__ == "__main__":
    main()
