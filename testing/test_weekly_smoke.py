"""Tests for the tools-respond smoke test (testing/mcp_smoke.py, testing/weekly_smoke.py). Offline, Linux or Mac."""
import http.server, json, os, shutil, sys, tempfile, textwrap, threading, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mcp_smoke as ms, weekly_smoke as ws  # noqa: E402

FAKE = textwrap.dedent('''
    import json, sys
    mode = sys.argv[1]
    TOOLS = {
      "ok": [{"name": "delete_all", "description": "Deletes everything", "inputSchema": {"type": "object"}},
             {"name": "list_items", "description": "List items", "annotations": {"readOnlyHint": True}, "inputSchema": {"type": "object"}}],
      "nosafe": [{"name": "echo", "description": "Echo", "inputSchema": {"type": "object", "required": ["message"], "properties": {"message": {"type": "string"}}}},
                 {"name": "write_file", "description": "writes", "inputSchema": {"type": "object"}}],
      "callerr": [{"name": "get_status", "description": "status", "inputSchema": {"type": "object"}}],
      "empty": [],
    }
    for line in sys.stdin:
        m = json.loads(line)
        if mode == "silent": continue
        if "id" not in m: continue
        r = {"jsonrpc": "2.0", "id": m["id"]}
        if m["method"] == "initialize": r["result"] = {"protocolVersion": "2025-06-18", "capabilities": {}, "serverInfo": {"name": "fake"}}
        elif m["method"] == "tools/list": r["result"] = {"tools": TOOLS[mode]}
        elif m["method"] == "tools/call":
            open(sys.argv[2], "a").write(m["params"]["name"] + "\\n")
            r["result"] = {"content": [], "isError": mode == "callerr"}
        sys.stdout.write(json.dumps(r) + "\\n"); sys.stdout.flush()
''')


class PickTests(unittest.TestCase):
    def test_annotated_beats_name_and_destructive_never_called(self):
        t, args, why = ms.pick_safe_tool([{"name": "get_x", "description": "x", "inputSchema": {}}, {"name": "zzz", "annotations": {"readOnlyHint": True}, "inputSchema": {}}, {"name": "delete_x", "description": "d", "inputSchema": {}}])
        self.assertEqual((t["name"], why), ("zzz", "annotated read-only"))
    def test_name_rule_and_wording_filter(self):
        self.assertEqual(ms.pick_safe_tool([{"name": "list_things", "description": "lists", "inputSchema": {}}])[0]["name"], "list_things")
        self.assertIsNone(ms.pick_safe_tool([{"name": "get_and_delete", "description": "x", "inputSchema": {}}])[0])
        self.assertIsNone(ms.pick_safe_tool([{"name": "get_x", "description": "Gets x then deletes it", "inputSchema": {}}])[0])
        self.assertIsNone(ms.pick_safe_tool([{"name": "getAndDeleteAll", "description": "x", "inputSchema": {}}])[0])
        self.assertIsNone(ms.pick_safe_tool([{"name": "get_x", "annotations": {"readOnlyHint": False}, "inputSchema": {}}])[0])
        self.assertIsNone(ms.pick_safe_tool([{"name": "list_x", "annotations": {"destructiveHint": True}, "inputSchema": {}}])[0])
    def test_required_args(self):
        self.assertEqual(ms.required_args({"required": ["a", "b"], "properties": {"a": {"default": 3}, "b": {"enum": ["x", "y"]}}}), ({"a": 3, "b": "x"}, True))
        self.assertEqual(ms.required_args({"required": ["a"], "properties": {"a": {"type": "string"}}})[1], False)
        self.assertEqual(ms.required_args(None), ({}, True))
    def test_fewest_args_first(self):
        t = ms.pick_safe_tool([{"name": "get_a", "inputSchema": {"required": ["k"], "properties": {"k": {"default": 1}}}, "annotations": {"readOnlyHint": True}}, {"name": "get_b", "inputSchema": {}, "annotations": {"readOnlyHint": True}}])[0]
        self.assertEqual(t["name"], "get_b")


class StdioTests(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.fake = os.path.join(self.d, "fake.py"); open(self.fake, "w").write(FAKE); self.calls = os.path.join(self.d, "calls.txt")
    def tearDown(self): shutil.rmtree(self.d)
    def run_mode(self, mode, boot=10):
        return ms.smoke(ms.Stdio([sys.executable, self.fake, mode, self.calls]), boot=boot, call_timeout=10)
    def called(self): return open(self.calls).read().split() if os.path.exists(self.calls) else []
    def test_responds_calls_only_the_safe_tool_once(self):
        r = self.run_mode("ok"); self.assertEqual((r["outcome"], r["tools"], r["call"]["tool"], r["call"]["result"], r["started"]), ("responds", 2, "list_items", "ok", True)); self.assertEqual(self.called(), ["list_items"])
    def test_no_safe_tool_makes_no_call(self):
        r = self.run_mode("nosafe"); self.assertEqual((r["outcome"], r["call"]), ("listed", None)); self.assertEqual(self.called(), [])
    def test_call_error_is_listed_not_responds(self):
        r = self.run_mode("callerr"); self.assertEqual((r["outcome"], r["call"]["result"]), ("listed", "error"))
    def test_zero_tools_started_true(self):
        r = self.run_mode("empty"); self.assertEqual((r["outcome"], r["started"], r["tools"]), ("no_response", True, 0))
    def test_silent_server_times_out_not_started(self):
        r = self.run_mode("silent", boot=2); self.assertEqual((r["outcome"], r["started"]), ("no_response", False))


class _H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        m = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if "id" not in m: self.send_response(202); self.end_headers(); return
        res = {"initialize": {"serverInfo": {"name": "h"}}, "tools/list": {"tools": [{"name": "get_time", "annotations": {"readOnlyHint": True}, "inputSchema": {}}]}, "tools/call": {"content": []}}[m["method"]]
        body = ("event: message\ndata: " + json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": res}) + "\n\n").encode()
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Mcp-Session-Id", "s1"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)


class HttpTests(unittest.TestCase):
    def test_http_sse_server(self):
        srv = http.server.HTTPServer(("127.0.0.1", 0), _H); threading.Thread(target=srv.serve_forever, daemon=True).start()
        try: r = ms.smoke(ms.Http(f"http://127.0.0.1:{srv.server_port}/mcp"), boot=10, call_timeout=10)
        finally: srv.shutdown()
        self.assertEqual((r["outcome"], r["call"]["tool"]), ("responds", "get_time"))
    def test_main_refuses_plain_http_and_headers(self):
        self.assertEqual(ms.main(["http", "http://example.com/mcp"]), 2)


def item(slug, cmd, typ="npm-mcp-package"):
    return {"slug": slug, "name": slug, "type": typ, "install": {"claude_code": cmd}}


class SelectTests(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); os.makedirs(os.path.join(self.d, "data/meta")); os.makedirs(os.path.join(self.d, "testing/results"))
        items = [item("a", "claude mcp add a -- npx -y pkg-a"), item("b", "claude mcp add b -- npx -y pkg-b"), item("c", "claude mcp add c -- uvx pkg-c"),
                 item("keyed", "claude mcp add k -- npx -y pkg-k --key $API_KEY"), item("hdr", "claude mcp add --transport http h https://h.example/mcp --header \"Authorization: Bearer $X\"", "mcp-server"),
                 item("web", "claude mcp add --transport http w https://w.example/mcp", "mcp-server"), item("failed", "claude mcp add f -- npx -y pkg-f"),
                 {"slug": "plug", "name": "plug", "type": "plugin", "install": {"claude_code": "/plugin install plug@x"}}, item("evil", "claude mcp add e -- npx -y x; rm -rf ~")]
        json.dump({"items": items}, open(os.path.join(self.d, "data/skills.json"), "w"))
        json.dump({"a": {"stars": 5}, "b": {"stars": 50}, "c": {"stars": 50}, "web": {"stars": 1}}, open(os.path.join(self.d, "data/meta/meta.json"), "w"))
        res = [{"slug": s, "agent": ag, "status": "pass"} for s in ("a", "b", "c", "keyed", "hdr", "web", "plug", "evil") for ag in ("claude_code", "codex")]
        res[2]["status"] = "fail"  # b fails in claude_code but passes in codex: still starts keyless
        res += [{"slug": "failed", "agent": "claude_code", "status": "fail"}]
        json.dump({"results": res}, open(os.path.join(self.d, "testing/results/2026-12-07.json"), "w"))
    def tearDown(self): shutil.rmtree(self.d)
    def test_selection_rules(self):
        t, basis = ws.select(self.d, 25)
        self.assertEqual([x["slug"] for x in t], ["c", "b", "a", "web"])  # stars desc, then agents passed; no keyed/header/plugin/failed/evil
        self.assertEqual(basis, "2026-12-07"); self.assertEqual(t[3]["kind"], "http")
        self.assertEqual([x["slug"] for x in ws.select(self.d, 2)[0]], ["c", "b"])
    def test_run_writes_file_and_time_box_marks_not_run(self):
        calls = []
        def runner(t, timeout=0, env=None): calls.append(t["slug"]); return {"outcome": "responds", "tools": 1, "call": {"tool": "x", "result": "ok"}}
        clock = iter([0, 0, 0, 5000, 5000, 5000, 5000, 5000, 5000])  # deadline 100s: first target starts, later ones are past it
        out = ws.run(self.d, "2026-12-08", deadline_s=100, jobs=1, runner=runner, now=lambda: next(clock))
        self.assertEqual(out["ran"] + out["not_run"], out["selected"]); self.assertGreaterEqual(out["not_run"], 1)
        f = json.load(open(os.path.join(self.d, "testing/smoke/2026-12-08.json"))); self.assertEqual(f["date"], "2026-12-08"); self.assertIn("not_run", f)
    def test_harness_problem_is_not_published_as_server_failure(self):
        bad = lambda t, timeout=0, env=None: {"outcome": "no_response", "tools": 0, "call": None, "detail": "did not start"}
        with self.assertRaises(RuntimeError): ws.run(self.d, "2026-12-08", runner=bad)
        self.assertFalse(os.path.exists(os.path.join(self.d, "testing/smoke/2026-12-08.json")))
        nosbx = lambda t, timeout=0, env=None: {"outcome": "no_response", "tools": 0, "call": None, "detail": "SANDBOX_UNAVAILABLE"}
        with self.assertRaises(RuntimeError): ws.run(self.d, "2026-12-08", runner=nosbx)
    def test_keeps_only_recent_files(self):
        os.makedirs(os.path.join(self.d, "testing/smoke"))
        for i in range(10): open(os.path.join(self.d, f"testing/smoke/2026-11-{10 + i:02d}.json"), "w").write("{}")
        ok = lambda t, timeout=0, env=None: {"outcome": "responds", "tools": 1, "call": {"tool": "x", "result": "ok"}}
        ws.run(self.d, "2026-12-08", runner=ok)
        self.assertEqual(len(os.listdir(os.path.join(self.d, "testing/smoke"))), ws.KEEP_FILES)


if __name__ == "__main__":
    unittest.main()
