#!/usr/bin/env node
/**
 * Smoke tests for the SkillMaxx stdio MCP server against local JSON fixtures.
 */
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { once } from "node:events";

const ROOT = dirname(fileURLToPath(import.meta.url));
const FIXTURES = join(ROOT, "fixtures");

let passed = 0;
let failed = 0;

function assert(cond, message) {
  if (cond) {
    passed++;
    console.log(`ok  ${message}`);
  } else {
    failed++;
    console.error(`not ok  ${message}`);
  }
}

function assertEqual(actual, expected, message) {
  const ok = actual === expected;
  if (!ok) console.error(`    expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)}`);
  assert(ok, message);
}

async function serveFixtures() {
  const files = {
    "/api/summary.json": join(FIXTURES, "api", "summary.json"),
    "/api/skills.json": join(FIXTURES, "api", "skills.json"),
    "/api/agents.json": join(FIXTURES, "api", "agents.json"),
    "/index.json": join(FIXTURES, "index.json"),
  };
  const server = createServer(async (req, res) => {
    const path = new URL(req.url, "http://127.0.0.1").pathname;
    const file = files[path];
    if (!file) {
      res.writeHead(404, { "content-type": "text/plain" });
      res.end("not found");
      return;
    }
    const body = await readFile(file);
    res.writeHead(200, { "content-type": "application/json; charset=utf-8" });
    res.end(body);
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  const { port } = server.address();
  return { server, base: `http://127.0.0.1:${port}` };
}

class McpClient {
  constructor(child) {
    this.child = child;
    this.buf = "";
    this.pending = new Map();
    this.nextId = 1;
    child.stdout.setEncoding("utf8");
    child.stdout.on("data", (chunk) => this.onData(chunk));
    child.stderr.setEncoding("utf8");
    this.stderr = "";
    child.stderr.on("data", (chunk) => {
      this.stderr += chunk;
    });
  }

  onData(chunk) {
    this.buf += chunk;
    while (true) {
      const nl = this.buf.indexOf("\n");
      if (nl === -1) break;
      const line = this.buf.slice(0, nl).trim();
      this.buf = this.buf.slice(nl + 1);
      if (!line) continue;
      let msg;
      try {
        msg = JSON.parse(line);
      } catch {
        continue;
      }
      if (msg.id !== undefined && this.pending.has(msg.id)) {
        const { resolve } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        resolve(msg);
      }
    }
  }

  notify(method, params) {
    this.child.stdin.write(JSON.stringify({ jsonrpc: "2.0", method, params }) + "\n");
  }

  request(method, params, timeoutMs = 8000) {
    const id = this.nextId++;
    const payload = { jsonrpc: "2.0", id, method };
    if (params !== undefined) payload.params = params;
    this.child.stdin.write(JSON.stringify(payload) + "\n");
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`timeout waiting for ${method} id=${id}; stderr=${this.stderr}`));
      }, timeoutMs);
      this.pending.set(id, {
        resolve: (msg) => {
          clearTimeout(timer);
          resolve(msg);
        },
      });
    });
  }

  async close() {
    this.child.stdin.end();
    this.child.kill("SIGTERM");
    await Promise.race([once(this.child, "exit"), new Promise((r) => setTimeout(r, 1000))]);
  }
}

function parseTool(msg) {
  if (msg.error) throw new Error(`JSON-RPC error: ${JSON.stringify(msg.error)}`);
  const text = msg.result?.content?.[0]?.text;
  if (!text) throw new Error(`missing tool text: ${JSON.stringify(msg)}`);
  return { result: msg.result, data: JSON.parse(text) };
}

async function main() {
  const { server, base } = await serveFixtures();
  const child = spawn(process.execPath, [join(ROOT, "index.mjs")], {
    env: { ...process.env, SKILLMAXX_API_BASE: base },
    stdio: ["pipe", "pipe", "pipe"],
  });
  const client = new McpClient(child);

  try {
    const init = await client.request("initialize", {
      protocolVersion: "2024-11-05",
      capabilities: {},
      clientInfo: { name: "skillmaxx-mcp-test", version: "1.0.0" },
    });
    assertEqual(init.jsonrpc, "2.0", "initialize is JSON-RPC 2.0");
    assert(init.result && init.result.serverInfo?.name === "skillmaxx", "initialize returns serverInfo.name skillmaxx");
    assert(Boolean(init.result?.protocolVersion), "initialize returns protocolVersion");
    assert(Boolean(init.result?.capabilities?.tools), "initialize advertises tools capability");

    client.notify("notifications/initialized");

    const ping = await client.request("ping");
    assert(ping.result && typeof ping.result === "object", "ping returns a result object");

    const listed = await client.request("tools/list");
    const names = (listed.result?.tools || []).map((t) => t.name).sort();
    assertEqual(
      names.join(","),
      "check_skill,compare_agents,get_nightly_summary,search_verified_skills",
      "tools/list returns the 4 SkillMaxx tools"
    );
    for (const tool of listed.result.tools) {
      assert(tool.inputSchema && tool.inputSchema.type === "object", `${tool.name} has an object inputSchema`);
      assert(tool.annotations?.readOnlyHint === true, `${tool.name} is marked read-only`);
    }

    const checkMsg = await client.request("tools/call", {
      name: "check_skill",
      arguments: { query: "browserless" },
    });
    const check = parseTool(checkMsg);
    assertEqual(check.result.isError, false, "check_skill browserless succeeds");
    assertEqual(check.data.found, true, "check_skill finds browserless");
    assertEqual(check.data.skill.slug, "browserless", "check_skill returns slug browserless");
    assertEqual(
      check.data.skill.agents.claude_code.label,
      "Requires API key / OAuth",
      "check_skill labels auth-gated Claude Code as Requires API key / OAuth"
    );
    assertEqual(check.data.skill.agents.cursor.status, "needs_key", "check_skill keeps needs_key machine status");
    assert(
      String(check.data.skill.install_command || "").includes("browserless"),
      "check_skill returns an install command"
    );
    assert(
      String(check.data.skill.url || "").includes("/skills/browserless/"),
      "check_skill returns the SkillMaxx page URL"
    );

    const searchMsg = await client.request("tools/call", {
      name: "search_verified_skills",
      arguments: { query: "mcp", agent: "claude-code", status: "pass", limit: 5 },
    });
    const search = parseTool(searchMsg);
    assertEqual(search.result.isError, false, "search_verified_skills succeeds");
    assert(search.data.matches.length >= 1, "search_verified_skills returns matches");
    assert(
      search.data.matches.every((m) => m.url && typeof m.pass_rate === "number"),
      "search_verified_skills matches include pass rates and URLs"
    );
    assert(
      search.data.matches.every((m) => m.agents.claude_code === "Pass"),
      "search_verified_skills pass + claude-code filter keeps passing Claude Code rows"
    );

    const needsKeyMsg = await client.request("tools/call", {
      name: "search_verified_skills",
      arguments: { status: "needs_key", category: "mcp servers" },
    });
    const needsKey = parseTool(needsKeyMsg);
    assert(
      needsKey.data.matches.some((m) => m.slug === "browserless"),
      "search_verified_skills finds auth-gated browserless"
    );

    const compareMsg = await client.request("tools/call", { name: "compare_agents", arguments: {} });
    const compare = parseTool(compareMsg);
    assertEqual(compare.result.isError, false, "compare_agents succeeds");
    assertEqual(compare.data.leaderboard.length, 5, "compare_agents returns all 5 harnesses");
    assertEqual(compare.data.leaderboard[0].name, "Grok Build", "compare_agents ranks the highest fixture pass rate first");
    assertEqual(compare.data.leaderboard[0].pass_rate, 100, "compare_agents includes live pass rates");
    assert(Boolean(compare.data.run_date), "compare_agents includes the nightly run date");

    const summaryMsg = await client.request("tools/call", { name: "get_nightly_summary", arguments: {} });
    const summary = parseTool(summaryMsg);
    assertEqual(summary.result.isError, false, "get_nightly_summary succeeds");
    assertEqual(summary.data.run_date, "2026-12-25", "get_nightly_summary returns the fixture report date");
    assertEqual(summary.data.totals.tested, 12, "get_nightly_summary returns tested count");
    assertEqual(summary.data.totals.passed, 6, "get_nightly_summary returns passed count");
    assertEqual(summary.data.totals.needs_key, 3, "get_nightly_summary returns auth-gated count");
    assertEqual(summary.data.totals.failed, 3, "get_nightly_summary returns failed count");
    assertEqual(
      summary.data.totals.needs_key_label,
      "Requires API key / OAuth",
      "get_nightly_summary labels auth-gated totals"
    );
    assert(
      String(summary.data.report_url || "").includes("/reports/2026-12-25/"),
      "get_nightly_summary returns the report URL"
    );
  } catch (err) {
    failed++;
    console.error("not ok  unexpected test error:", err && err.stack ? err.stack : err);
    if (client.stderr) console.error(client.stderr);
  } finally {
    await client.close();
    server.close();
  }

  console.log(`\n${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
}

main();
