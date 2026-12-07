"""Tests for the weekly registry auto-ingest (testing/weekly_ingest.py, gap 5). Offline, uses a saved registry fixture.
Run: python3 -m unittest testing.test_weekly_ingest"""
import copy, json, os, shutil, sys, tempfile, unittest, urllib.error
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import weekly, weekly_ingest as wi  # noqa: E402

OFFICIAL = "io.modelcontextprotocol.registry/official"


def entry(name, packages=None, remotes=None, status="active", repo=None, desc="An MCP server.", title=None):
    s = {"name": name, "description": desc, "version": "1.0.0"}
    if title: s["title"] = title
    if packages: s["packages"] = packages
    if remotes: s["remotes"] = remotes
    if repo: s["repository"] = {"url": repo, "source": "github"}
    return {"server": s, "_meta": {OFFICIAL: {"status": status, "isLatest": True}}}


def npm(identifier, runtime=None, package_args=None, env=None, hint="npx"):
    p = {"registryType": "npm", "identifier": identifier, "transport": {"type": "stdio"}, "runtimeHint": hint}
    if runtime: p["runtimeArguments"] = runtime
    if package_args: p["packageArguments"] = package_args
    if env: p["environmentVariables"] = env
    return p


def pos(v, **kw): return {"type": "positional", "value": v, **kw}


class CommandTests(unittest.TestCase):
    def test_plain_npm_gets_dash_y(self):
        self.assertEqual(wi.start_command(npm("@scope/mcp-a"))[0], ["npx", "-y", "@scope/mcp-a"])

    def test_runtime_subcommand_goes_after_package(self):
        self.assertEqual(wi.start_command(npm("firebase-tools", runtime=[pos("mcp")]))[0], ["npx", "-y", "firebase-tools", "mcp"])

    def test_package_arguments_after_package(self):
        self.assertEqual(wi.start_command(npm("fallow", package_args=[pos("mcp-server")], hint=None))[0], ["npx", "-y", "fallow", "mcp-server"])

    def test_npx_package_flag_command(self):
        p = npm("pm-claude-skills", runtime=[pos("-y"), pos("-p"), pos("pm-claude-skills"), pos("pm-claude-skills-mcp")])
        self.assertEqual(wi.start_command(p)[0], ["npx", "-y", "-p", "pm-claude-skills", "pm-claude-skills-mcp"])
        dangling = npm("x", runtime=[pos("-p")])
        self.assertIsNone(wi.start_command(dangling)[0])

    def test_pypi_uvx_with_from(self):
        p = {"registryType": "pypi", "identifier": "claimidx-mcp", "transport": {"type": "stdio"}, "runtimeHint": "uvx",
             "runtimeArguments": [{"type": "named", "name": "--from", "value": "claimidx[server]"}]}
        self.assertEqual(wi.start_command(p)[0], ["uvx", "--from", "claimidx[server]", "claimidx-mcp"])

    def test_keys_templates_and_other_runtimes_are_skipped(self):
        self.assertIsNone(wi.start_command(npm("k", env=[{"name": "API_KEY", "isRequired": True, "isSecret": True}]))[0])
        self.assertIsNone(wi.start_command(npm("t", package_args=[{"type": "positional", "value": "{path}", "isRequired": True}]))[0])
        self.assertIsNone(wi.start_command(npm("r", package_args=[{"type": "positional", "isRequired": True}]))[0])
        self.assertIsNone(wi.start_command(npm("d", hint="docker"))[0])
        self.assertIsNone(wi.start_command({"registryType": "oci", "identifier": "x", "transport": {"type": "stdio"}})[0])


class CandidateTests(unittest.TestCase):
    def test_filters_status_remote_and_duplicates(self):
        entries = [
            entry("a/one", [npm("one-mcp")]),
            entry("a/one-copy", [npm("one-mcp")]),                       # same package listed twice
            entry("a/dep", [npm("dep-mcp")], status="deprecated"),
            entry("a/remote", remotes=[{"type": "streamable-http", "url": "https://x.example/mcp"}]),
            entry("a/keyed", [npm("keyed-mcp", env=[{"name": "K", "isRequired": True}])]),
        ]
        c, st = wi.registry_candidates(entries)
        self.assertEqual([x["package"] for x in c], ["one-mcp"])
        self.assertEqual(st["remote_only"], 1)
        self.assertEqual(st["not_installable"], 1)

    def test_dedupe_against_catalog(self):
        items = [
            {"slug": "mcp-memory", "type": "mcp-server", "install": {"claude_code": "claude mcp add memory -- npx -y @modelcontextprotocol/server-memory"},
             "source_url": "https://github.com/modelcontextprotocol/servers/tree/main/src/memory", "listings": []},
            {"slug": "some-plugin", "type": "plugin", "install": {}, "source_url": "https://github.com/acme/plugin", "listings": []},
        ]
        idx = wi.catalog_index(items)
        cands = [
            {"registry_name": "io.github.x/mem", "kind": "npm", "package": "@modelcontextprotocol/server-memory", "repo": None},
            {"registry_name": "io.github.acme/mcp", "kind": "npm", "package": "acme-mcp", "repo": "acme/plugin"},
            {"registry_name": "io.github.b/browser-use", "kind": "pypi", "package": "browser_use", "repo": None},
            {"registry_name": "io.github.n/new", "kind": "npm", "package": "new-mcp", "repo": "n/new"},
            {"registry_name": "io.github.o/old", "kind": "npm", "package": "old-mcp", "repo": None},
        ]
        items.append({"slug": "browser-use", "type": "skill", "install": {}, "listings": []})
        idx = wi.catalog_index(items)
        keep, dup = wi.dedupe(cands, idx, {"old-mcp"})
        self.assertEqual([c["package"] for c in keep], ["new-mcp"])
        self.assertEqual(dup, {"package": 1, "repo": 1, "registry_name": 0, "slug": 1, "excluded": 1})


class IngestTests(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.d, "data"))
        shutil.copy(REPO / "data/skills.json", os.path.join(self.d, "data"))
        self.before = open(os.path.join(self.d, "data/skills.json"), encoding="utf-8").read()
        self.entries = [entry(f"io.github.t/new-{i}", [npm(f"new-mcp-{i}")], repo=f"https://github.com/t/new-{i}",
                              title=f"New {i}", desc="Brand {{ new }} MCP server") for i in range(6)]
        self.entries += [entry("io.github.p/py", [{"registryType": "pypi", "identifier": "py-mcp", "transport": {"type": "stdio"}}])]
        self.entries += [entry("io.github.m/mem", [npm("@modelcontextprotocol/server-memory")])]
        self.stars = {f"t/new-{i}": 1000 - i for i in range(6)}
        self.stars["p/py"] = 5000
        self.entries[6]["server"]["repository"] = {"url": "https://github.com/p/py"}

    def tearDown(self): shutil.rmtree(self.d)

    def fetch(self, url):
        if url.startswith(wi.REGISTRY):
            n = len(self.entries)
            return {"servers": self.entries + [entry(f"pad/{i}", remotes=[{"type": "streamable-http", "url": "https://p"}]) for i in range(wi.MIN_REGISTRY - n)],
                    "metadata": {}}
        raise urllib.error.HTTPError(url, 404, "nf", None, None)

    def run_ingest(self, **kw):
        return wi.ingest(self.d, "2026-12-08", fetch=self.fetch, stars_fn=lambda repos: ({k: v for k, v in self.stars.items()}, None),
                         exists=lambda k, n: True, **kw)

    def test_dry_run_writes_nothing_and_ranks_by_downloads(self):
        S, chosen, report = self.run_ingest(limit=3, dry_run=True)
        self.assertEqual([c["package"] for c in chosen], ["py-mcp", "new-mcp-0", "new-mcp-1"])
        self.assertEqual(S["added"], 3)
        self.assertEqual(open(os.path.join(self.d, "data/skills.json"), encoding="utf-8").read(), self.before)
        self.assertFalse(os.path.exists(os.path.join(self.d, "growth/catalog/ingest-2026-12-08.md")))
        self.assertIn("Would be added", report)

    def test_adds_untested_candidates_in_catalog_format(self):
        S, chosen, _ = self.run_ingest(limit=2)
        data = json.load(open(os.path.join(self.d, "data/skills.json"), encoding="utf-8"))
        old = json.loads(self.before)["items"]
        self.assertEqual(len(data["items"]), len(old) + 2)
        self.assertEqual(data["items"][:len(old)], old)
        py = data["items"][len(old)]
        self.assertEqual(py["slug"], "py-mcp")
        self.assertEqual(py["type"], "mcp-server")
        self.assertEqual(py["install"]["claude_code"], "claude mcp add pymcp -- uvx py-mcp")
        npm_it = data["items"][len(old) + 1]
        self.assertEqual(npm_it["type"], "npm-mcp-package")
        self.assertEqual(set(npm_it["compatibility"].values()), {"unknown"})
        self.assertNotIn("{{", npm_it["description"])
        self.assertIn("official MCP registry (io.github.t/new-0)", npm_it["notes"])
        for k in ("slug", "name", "description", "source_url", "category", "type", "install", "compatibility", "compat_sources", "listings", "listing_url", "notes"):
            self.assertIn(k, npm_it)
        self.assertTrue(os.path.exists(os.path.join(self.d, "growth/catalog/ingest-2026-12-08.md")))
        # second run: the added ones are now catalog items, so they are not added again
        S2, chosen2, _ = self.run_ingest(limit=2)
        self.assertEqual([c["package"] for c in chosen2], ["new-mcp-1", "new-mcp-2"])

    def test_small_registry_fails_without_writing(self):
        self.entries = self.entries[:2]
        orig = wi.MIN_REGISTRY
        try:
            wi.MIN_REGISTRY = 50
            with self.assertRaises(wi.IngestError):
                wi.ingest(self.d, "2026-12-08", fetch=lambda url: {"servers": self.entries, "metadata": {}},
                          stars_fn=lambda repos: ({}, None), exists=lambda k, n: True)
        finally:
            wi.MIN_REGISTRY = orig
        self.assertEqual(open(os.path.join(self.d, "data/skills.json"), encoding="utf-8").read(), self.before)


    def test_stars_failure_adds_nothing(self):
        with self.assertRaises(wi.IngestError):
            wi.ingest(self.d, "2026-12-08", fetch=self.fetch, stars_fn=lambda repos: ({}, "gh not installed"), exists=lambda k, n: True)
        self.assertEqual(open(os.path.join(self.d, "data/skills.json"), encoding="utf-8").read(), self.before)

    def test_one_candidate_per_repo_and_zero_stars_skipped(self):
        self.stars["t/new-1"] = 1000  # same star count as new-0 but different repo
        self.entries[1]["server"]["repository"] = {"url": "https://github.com/t/new-0"}  # new-mcp-1 shares new-0's repo
        self.stars["t/new-5"] = 0
        S, chosen, _ = self.run_ingest(limit=10, dry_run=True)
        pkgs = [c["package"] for c in chosen]
        self.assertNotIn("new-mcp-1", pkgs)
        self.assertNotIn("new-mcp-5", pkgs)
        self.assertEqual(pkgs[0], "py-mcp")


class GitHubStarsTests(unittest.TestCase):
    def test_batches_and_missing_repos(self):
        calls = []
        def runner(q):
            calls.append(q)
            data = {}
            for m in __import__("re").finditer(r'r(\d+): repository\(owner: "([^"]+)", name: "([^"]+)"\)', q):
                i, o, n = m.groups()
                data[f"r{i}"] = None if n == "gone" else {"stargazerCount": 7}
            return {"data": data}
        stars, err = wi.github_stars(["a/one", "b/gone", "c/three"], runner=runner, batch=2)
        self.assertIsNone(err)
        self.assertEqual(stars, {"a/one": 7, "b/gone": None, "c/three": 7})
        self.assertEqual(len(calls), 2)

    def test_all_queries_fail(self):
        def runner(q): raise RuntimeError("gh api graphql failed: not logged in")
        stars, err = wi.github_stars(["a/one"], runner=runner)
        self.assertEqual(stars, {})
        self.assertIn("not logged in", err)


class StageOrderTests(unittest.TestCase):
    def test_ingest_is_the_last_weekly_stage(self):
        self.assertEqual([s[0] for s in weekly.STAGES], ["refresh", "meta", "smoke", "ingest"])


if __name__ == "__main__":
    unittest.main()
