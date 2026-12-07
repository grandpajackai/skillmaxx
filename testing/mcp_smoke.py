#!/usr/bin/env python3
"""Tools-respond smoke test for ONE MCP server (weekly job, gap 4). Stdlib only. Runs INSIDE the sandbox (testing/sbx.sh),
mounted at /tmp/smx-testing like mcp_probe.py: throwaway HOME, no credentials, no API keys.

  mcp_smoke.py stdio -- <command> [args...]     start a local server and talk MCP over stdin/stdout
  mcp_smoke.py http  <url>                      talk MCP over streamable HTTP to a hosted server (no headers, keyless only)

Does exactly this, nothing more: initialize -> tools/list -> at most ONE tools/call, chosen by pick_safe_tool():
a tool that (a) is annotated readOnlyHint=true and not destructiveHint, or (b) is named like a plain read (get_/list_/read_/
search_/describe_/status/version/info/ping/echo/time ...) with no destructive wording in its description, and whose required
arguments are all satisfiable from the schema (no required args, or each has a default / enum / const). Annotated tools win.
No such tool: no call is made. Prints one line: SMOKE {json}.

  outcome "responds"     started, listed >= 1 tool, and the one read-only call came back without an error
  outcome "listed"       started and listed tools, but there is no safe call to try, or the call returned an error / timed out
  outcome "no_response"  did not start or did not answer initialize ("started": false), or answered initialize but listed zero tools ("started": true)
"""
import json, os, queue, re, subprocess, sys, threading, time, urllib.error, urllib.request

READ_NAME = re.compile(r"^(get|list|read|search|describe|show|status|version|info|ping|echo|whoami|health|now|time|current|lookup|find|query|fetch)([_\-.A-Z0-9]|$)", re.I)
BAD_WORDS = re.compile(r"\b(delete|remove|write|create|send|post|update|execut|run|drop|kill|insert|modify|overwrite|commit|push|deploy|install|purchase|pay|transfer|publish)\w*", re.I)
PROTO = "2025-06-18"


def words(s):
    """tool name -> space separated words (get_and_delete, getAndDelete, get-and-delete all become 'get and delete'), so \\b works."""
    return re.sub(r"[_\-.]+", " ", re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", s or ""))


def required_args(schema):
    """({name: value}, ok): fill each required arg from default / const / first enum; ok False if any cannot be filled."""
    schema = schema or {}
    props = schema.get("properties") or {}
    args = {}
    for name in schema.get("required") or []:
        p = props.get(name) or {}
        if "default" in p: args[name] = p["default"]
        elif "const" in p: args[name] = p["const"]
        elif p.get("enum"): args[name] = p["enum"][0]
        else: return {}, False
    return args, True


def pick_safe_tool(tools):
    """(tool, args, why) for the one safe read-only call, or (None, None, reason)."""
    best = None
    for t in tools or []:
        name = t.get("name") or ""
        ann = t.get("annotations") or {}
        desc = (t.get("description") or "")[:400]
        args, ok = required_args(t.get("inputSchema"))
        if not ok: continue
        if ann.get("readOnlyHint") is True and ann.get("destructiveHint") is not True: tier = 0; why = "annotated read-only"
        elif READ_NAME.match(name) and not BAD_WORDS.search(words(name)) and not BAD_WORDS.search(desc) and ann.get("destructiveHint") is not True and ann.get("readOnlyHint") is not False:
            tier = 1; why = "read-only by name"
        else: continue
        key = (tier, len(args), name)
        if best is None or key < best[0]: best = (key, t, args, why)
    if not best: return None, None, "no tool with a safe read-only call (all need arguments we cannot fill, or are not read-only)"
    return best[1], best[2], best[3]


class Stdio:
    def __init__(self, cmd):
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.q = queue.Queue(); threading.Thread(target=lambda: [self.q.put(l) for l in self.p.stdout], daemon=True).start()
    def send(self, m): self.p.stdin.write(json.dumps(m) + "\n"); self.p.stdin.flush()
    def request(self, i, method, params, timeout):
        self.send({"jsonrpc": "2.0", "id": i, "method": method, "params": params})
        end = time.time() + timeout
        while True:
            try: l = self.q.get(timeout=max(0.1, end - time.time()))
            except queue.Empty: return None
            try: m = json.loads(l)
            except Exception: continue
            if m.get("id") == i: return m
            if time.time() > end: return None
    def notify(self, method): self.send({"jsonrpc": "2.0", "method": method})
    def close(self):
        try: self.p.kill()
        except Exception: pass


class Http:
    def __init__(self, url): self.url = url; self.sid = None
    def _post(self, body, timeout):
        h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": "skillmaxx-smoke/1.0 (+https://skillmaxx.gilventures.ai)", "MCP-Protocol-Version": PROTO}
        if self.sid: h["Mcp-Session-Id"] = self.sid
        r = urllib.request.urlopen(urllib.request.Request(self.url, data=json.dumps(body).encode(), headers=h, method="POST"), timeout=timeout)
        self.sid = r.headers.get("Mcp-Session-Id") or self.sid
        raw = r.read(2_000_000).decode("utf-8", "replace"); ct = r.headers.get("Content-Type", "")
        return raw, ct
    def request(self, i, method, params, timeout):
        try: raw, ct = self._post({"jsonrpc": "2.0", "id": i, "method": method, "params": params}, timeout)
        except Exception: return None
        if "event-stream" in ct:
            for line in raw.splitlines():
                if line.startswith("data:"):
                    try: m = json.loads(line[5:].strip())
                    except Exception: continue
                    if m.get("id") == i: return m
            return None
        try: m = json.loads(raw)
        except Exception: return None
        if isinstance(m, list): m = next((x for x in m if x.get("id") == i), None)
        return m
    def notify(self, method):
        try: self._post({"jsonrpc": "2.0", "method": method}, 15)
        except Exception: pass
    def close(self): pass


def smoke(client, boot=120, call_timeout=25):
    out = {"outcome": "no_response", "started": False, "tools": 0, "call": None, "detail": ""}
    t0 = time.time()
    try:
        r = client.request(1, "initialize", {"protocolVersion": PROTO, "capabilities": {}, "clientInfo": {"name": "skillmaxx-smoke", "version": "1"}}, boot)
        if not r or "result" not in r: out["detail"] = "no initialize result"; return out
        out["started"] = True
        out["server"] = ((r["result"].get("serverInfo") or {}).get("name") or "")[:60]
        client.notify("notifications/initialized")
        tools, cursor, n = [], None, 2
        for _ in range(5):  # follow tools/list pagination, bounded
            r = client.request(n, "tools/list", ({"cursor": cursor} if cursor else {}), 40); n += 1
            if not r or "result" not in r: break
            tools += r["result"].get("tools") or []; cursor = r["result"].get("nextCursor")
            if not cursor: break
        out["tools"] = len(tools)
        if not tools: out["detail"] = "initialize ok but tools/list returned no tools"; return out
        out["outcome"] = "listed"; out["names"] = [t.get("name") for t in tools[:6]]
        tool, args, why = pick_safe_tool(tools)
        if not tool: out["detail"] = why; return out
        c0 = time.time()
        r = client.request(n, "tools/call", {"name": tool["name"], "arguments": args}, call_timeout)
        call = {"tool": tool["name"], "why": why, "ms": int((time.time() - c0) * 1000)}
        if r is None: call["result"] = "timeout"; out["detail"] = "the read-only call did not answer in time"
        elif "error" in r: call["result"] = "error"; call["error"] = str((r["error"] or {}).get("message", ""))[:120]; out["detail"] = "the read-only call returned an error"
        elif (r.get("result") or {}).get("isError"): call["result"] = "error"; out["detail"] = "the read-only call returned isError"
        else: call["result"] = "ok"; out["outcome"] = "responds"
        out["call"] = call
        return out
    except Exception as e:
        out["detail"] = f"{type(e).__name__}: {e}"[:160]; return out
    finally:
        out["seconds"] = int(time.time() - t0); client.close()


def main(argv):
    if len(argv) >= 3 and argv[0] == "stdio" and argv[1] == "--":
        try: client = Stdio(argv[2:])
        except Exception as e: print("SMOKE " + json.dumps({"outcome": "no_response", "tools": 0, "call": None, "detail": f"could not start: {e}"[:160]})); return 1
    elif len(argv) == 2 and argv[0] == "http" and argv[1].startswith("https://"):
        client = Http(argv[1])
    else:
        print(__doc__); return 2
    print("SMOKE " + json.dumps(smoke(client)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
