"""Shared auth-required classification for the nightly harness and daily reports.

A keyless sandbox result whose log shows a missing API key, token, HTTP 401, OAuth,
or "Needs authentication" / "requires authentication" is needs_key (auth required),
not a broken install. The same rule applies to every skill and MCP.
"""
import re

# Keep the original key/token phrases, then add the remote-MCP auth wording that
# Claude Code ("Needs authentication"), Cursor ("requires_authentication"),
# HTTP 401 bodies, and OAuth login prompts actually emit.
KEY = re.compile(
    r"api[_ -]?key|access[_ ]token|_token\b|\btoken (is )?(required|missing|not set)|"
    r"environment variables?\b.{0,40}(not set|required|missing)|"
    r"(missing|invalid) (required )?environment|is not set|credentials?\b|"
    r"unauthori[sz]ed|\b401\b|personal access token|"
    r"needs authentication|requires[_ ]authentication|requires authentication|"
    r"authenticate via oauth|\boauth\b|mcp login|please run:.{0,40}login|"
    r"login required|sign[- ]?in required|auth required|"
    r"no .{0,80}(api[_ -]?)?token",
    re.I,
)


def log_text(result):
    """Combined current + first-attempt logs for one harness result."""
    if not result:
        return ""
    return (result.get("log") or "") + "\n" + (result.get("first_log") or "")


def auth_required(log):
    """True when a log excerpt shows the install stopped on auth, not a broken load."""
    return bool(KEY.search(log or ""))


def result_status(ok, log):
    """Harness status for one install: pass, needs_key, or fail."""
    if ok:
        return "pass"
    return "needs_key" if auth_required(log) else "fail"


def keyed_slugs(results):
    """Slugs whose failure on any agent is auth-required (slug-level, same as daily reports)."""
    out = set()
    for r in results or []:
        st = r.get("status")
        if st == "needs_key" or (st != "pass" and auth_required(log_text(r))):
            out.add(r["slug"])
    return out


def apply_auth_status(results):
    """Rewrite fail -> needs_key for auth logs, including sibling fails on the same slug.

    Codex often records TIMEOUT while Claude Code and Cursor already printed the
    auth requirement. Those sibling fails stay needs_key, not broken.
    """
    keys = keyed_slugs(results)
    for r in results or []:
        if r.get("status") == "pass":
            continue
        if r.get("status") == "needs_key" or r.get("slug") in keys or auth_required(log_text(r)):
            r["status"] = "needs_key"
    return results
