#!/usr/bin/env python3
"""Auth-required classification is global: Browserless, superagnt, and existing needs-key MCPs."""
import json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from auth_status import apply_auth_status, auth_required, keyed_slugs, result_status
import daily_report as dr

BROWSERLESS_CLAUDE = (
    "Added HTTP MCP server browserless with URL: https://mcp.browserless.io/mcp to user config\n"
    "browserless: https://mcp.browserless.io/mcp (HTTP) - ! Needs authentication"
)
BROWSERLESS_CURSOR = (
    "Enabled and approved MCP server: browserless\n"
    "browserless: requires_authentication\n"
    "MCP 'browserless' requires authentication.\n"
    "Please run: agent mcp login browserless"
)
BROWSERLESS_CODEX = "TIMEOUT after 300s"
SUPERAGNT_CLAUDE = "superagnt: https://mcp.superagnt.com/mcp (HTTP) - ! Needs authentication"
SUPERAGNT_CURSOR = "MCP 'superagnt' requires authentication."
HTTP_401 = 'MCP initialize POST returned HTTP 401 ("No Browserless API token provided ... or authenticate via OAuth")'
CURRENTS = "Error: CURRENTS_API_KEY is not set"
REAL_FAIL = "Status: ✘ disabled\nFailed to connect: connection refused"


class AuthStatusTest(unittest.TestCase):
    def test_browserless_and_superagnt_logs_are_auth_required(self):
        for log in (BROWSERLESS_CLAUDE, BROWSERLESS_CURSOR, SUPERAGNT_CLAUDE, SUPERAGNT_CURSOR, HTTP_401, CURRENTS):
            self.assertTrue(auth_required(log), log)
            self.assertEqual(result_status(False, log), "needs_key")
        self.assertFalse(auth_required(REAL_FAIL))
        self.assertEqual(result_status(False, REAL_FAIL), "fail")
        self.assertEqual(result_status(True, BROWSERLESS_CLAUDE), "pass")
        self.assertFalse(auth_required(BROWSERLESS_CODEX))

    def test_slug_level_marks_codex_timeout_when_sibling_needs_auth(self):
        rows = [
            {"slug": "browserless", "agent": "claude_code", "status": "fail", "log": BROWSERLESS_CLAUDE},
            {"slug": "browserless", "agent": "codex", "status": "fail", "log": BROWSERLESS_CODEX},
            {"slug": "browserless", "agent": "cursor", "status": "fail", "log": BROWSERLESS_CURSOR},
            {"slug": "superagnt", "agent": "claude_code", "status": "fail", "log": SUPERAGNT_CLAUDE},
            {"slug": "superagnt", "agent": "codex", "status": "fail", "log": BROWSERLESS_CODEX},
            {"slug": "superagnt", "agent": "cursor", "status": "fail", "log": SUPERAGNT_CURSOR},
            {"slug": "broken-mcp", "agent": "claude_code", "status": "fail", "log": REAL_FAIL},
        ]
        apply_auth_status(rows)
        by = {(r["slug"], r["agent"]): r["status"] for r in rows}
        self.assertEqual(by[("browserless", "claude_code")], "needs_key")
        self.assertEqual(by[("browserless", "codex")], "needs_key")
        self.assertEqual(by[("browserless", "cursor")], "needs_key")
        self.assertEqual(by[("superagnt", "codex")], "needs_key")
        self.assertEqual(by[("broken-mcp", "claude_code")], "fail")
        self.assertEqual(keyed_slugs(rows), {"browserless", "superagnt"})

    def test_latest_nightly_classifies_auth_gated_mcps_as_needs_key(self):
        with open(os.path.join(ROOT, "testing/results/2026-12-22.json")) as f:
            results = json.load(f)
        keys = dr.keyed(results)
        self.assertIn("browserless", keys)
        self.assertIn("superagnt", keys)
        self.assertIn("currents-mcp", keys)
        self.assertIn("postman-postman-mcp-server", keys)
        self.assertIn("xainvault", keys)
        runs = [results]
        rows, *_ = dr.classify(runs, 0)
        for slug in ("browserless", "superagnt", "currents-mcp"):
            agents = [a for (s, a) in rows if s == slug]
            self.assertTrue(agents, slug)
            for a in agents:
                self.assertEqual(rows[(slug, a)]["s"], "needs_key", f"{slug} {a}")
                self.assertNotEqual(rows[(slug, a)]["s"], "broken")

    def test_existing_needs_key_logs_still_match(self):
        with open(os.path.join(ROOT, "testing/results/2026-12-22.json")) as f:
            run = json.load(f)
        keys = keyed_slugs(run["results"])
        for slug in ("currents-mcp", "postman-postman-mcp-server", "zereight-mcp-gitlab", "xainvault"):
            self.assertIn(slug, keys)
        cursor = next(r for r in run["results"] if r["slug"] == "currents-mcp" and r["agent"] == "cursor")
        self.assertTrue(auth_required((cursor.get("log") or "") + (cursor.get("first_log") or "")))


if __name__ == "__main__":
    unittest.main()
