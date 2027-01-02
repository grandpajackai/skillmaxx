#!/usr/bin/env node
/**
 * SkillMaxx MCP server: zero-auth, read-only stdio JSON-RPC 2.0.
 * Queries the public static JSON API and exposes four lookup tools.
 */
import { stdin, stdout, stderr } from "node:process";

const SERVER_NAME = "skillmaxx";
const SERVER_VERSION = "1.0.0";
const PROTOCOL_VERSIONS = ["2025-06-18", "2025-03-26", "2024-11-05"];
const DEFAULT_PROTOCOL = "2024-11-05";
const TTL_MS = 5 * 60 * 1000;
const API_BASE = String(process.env.SKILLMAXX_API_BASE || "https://skillmaxx.gilventures.ai").replace(/\/$/, "");

const AGENT_KEYS = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const AGENT_NAMES = {
  claude_code: "Claude Code",
  codex: "Codex",
  grok_build: "Grok Build",
  cursor: "Cursor",
  pi: "Pi",
};
const AGENT_ALIASES = {
  claude_code: "claude_code",
  "claude-code": "claude_code",
  claude: "claude_code",
  codex: "codex",
  grok_build: "grok_build",
  "grok-build": "grok_build",
  grok: "grok_build",
  cursor: "cursor",
  pi: "pi",
};

const STATUS_LABEL = {
  passed: "Pass",
  needs_key: "Requires API key / OAuth",
  failed: "Failed",
  not_applicable: "Not tested",
};

const cache = new Map();
let initialized = false;
let useContentLength = false;
let buffer = Buffer.alloc(0);

const TOOLS = [
  {
    name: "check_skill",
    description:
      "Look up a SkillMaxx skill, plugin or MCP server by slug or name. Returns the latest nightly pass / Requires API key / OAuth / fail status across Claude Code, Codex, Grok Build, Cursor and Pi, plus install commands and the SkillMaxx page URL.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Skill slug or name, for example browserless or Browserless MCP." },
        slug: { type: "string", description: "Alias for query." },
        name: { type: "string", description: "Alias for query." },
      },
    },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: true },
  },
  {
    name: "search_verified_skills",
    description:
      "Search SkillMaxx's nightly-tested add-ons by text query, agent (claude-code, codex, cursor, grok-build, pi), status (pass or needs_key), or category. Returns top matches with pass rates and SkillMaxx URLs.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Optional text match against slug, name, category or kind." },
        agent: {
          type: "string",
          description: "Optional harness filter: claude-code, codex, cursor, grok-build, or pi.",
        },
        status: {
          type: "string",
          description: "Optional status filter: pass (or passed) or needs_key. Auth-gated results are needs_key, never failed.",
        },
        category: { type: "string", description: "Optional category, for example mcp servers or development." },
        limit: { type: "integer", description: "Maximum matches to return (default 10, max 50)." },
      },
    },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: true },
  },
  {
    name: "compare_agents",
    description:
      "Return the live nightly pass-rate leaderboard across Claude Code, Codex, Grok Build, Cursor and Pi from SkillMaxx /api/agents.json and /api/summary.json.",
    inputSchema: { type: "object", properties: {} },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: true },
  },
  {
    name: "get_nightly_summary",
    description:
      "Return the latest SkillMaxx nightly report date, totals for tested / passed / Requires API key / OAuth / failed installs, and the report URL.",
    inputSchema: { type: "object", properties: {} },
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: true },
  },
];

function log(...args) {
  stderr.write(args.map(String).join(" ") + "\n");
}

function send(msg) {
  const json = JSON.stringify(msg);
  if (useContentLength) {
    const body = Buffer.from(json, "utf8");
    stdout.write(`Content-Length: ${body.length}\r\n\r\n`);
    stdout.write(body);
  } else {
    stdout.write(json + "\n");
  }
}

function rpcResult(id, result) {
  send({ jsonrpc: "2.0", id, result });
}

function rpcError(id, code, message, data) {
  const error = { code, message };
  if (data !== undefined) error.data = data;
  send({ jsonrpc: "2.0", id: id ?? null, error });
}

function toolText(payload, isError = false) {
  const text = typeof payload === "string" ? payload : JSON.stringify(payload, null, 2);
  return { content: [{ type: "text", text }], isError };
}

function normalizeAgent(value) {
  if (!value) return null;
  const key = String(value).trim().toLowerCase().replace(/\s+/g, "-");
  return AGENT_ALIASES[key] || AGENT_ALIASES[key.replace(/-/g, "_")] || null;
}

function normalizeStatus(value) {
  if (!value) return null;
  const s = String(value).trim().toLowerCase().replace(/[\s-]+/g, "_");
  if (s === "pass" || s === "passed") return "passed";
  if (s === "needs_key" || s === "need_key" || s === "auth" || s === "auth_gated") return "needs_key";
  if (s === "fail" || s === "failed") return "failed";
  return s;
}

function passRate(pass, tested) {
  if (!tested) return 0;
  return Math.round((pass * 1000) / tested) / 10;
}

function labelStatus(st) {
  return STATUS_LABEL[st] || st || "Not tested";
}

async function fetchJson(path) {
  const now = Date.now();
  const hit = cache.get(path);
  if (hit && now - hit.at < TTL_MS) return hit.data;
  const url = API_BASE + path;
  const res = await fetch(url, {
    headers: { accept: "application/json", "user-agent": `${SERVER_NAME}-mcp/${SERVER_VERSION}` },
  });
  if (!res.ok) {
    const err = new Error(`SkillMaxx API ${path} returned HTTP ${res.status}`);
    err.status = res.status;
    throw err;
  }
  const data = await res.json();
  cache.set(path, { at: now, data });
  return data;
}

async function loadCatalog() {
  const [summary, skills, agents] = await Promise.all([
    fetchJson("/api/summary.json"),
    fetchJson("/api/skills.json"),
    fetchJson("/api/agents.json"),
  ]);
  let index = [];
  try {
    index = await fetchJson("/index.json");
  } catch (err) {
    log("optional /index.json unavailable:", err.message);
  }
  const installBySlug = {};
  if (Array.isArray(index)) {
    for (const row of index) {
      if (row && row.s) installBySlug[row.s] = row.i || {};
    }
  }
  return { summary, skills, agents, installBySlug };
}

function siteUrlFrom(summary) {
  const docs = summary?.links?.docs;
  if (docs) {
    try {
      return new URL(docs).origin;
    } catch {
      /* fall through */
    }
  }
  return API_BASE;
}

function skillHaystack(item) {
  return [item.slug, item.name, item.category, item.kind].filter(Boolean).join(" ").toLowerCase();
}

function findSkills(items, query) {
  const q = String(query || "").trim().toLowerCase();
  if (!q) return [];
  const exact = items.filter(
    (s) => s.slug.toLowerCase() === q || String(s.name || "").toLowerCase() === q
  );
  if (exact.length) return exact;
  const starts = items.filter(
    (s) => s.slug.toLowerCase().startsWith(q) || String(s.name || "").toLowerCase().startsWith(q)
  );
  if (starts.length) return starts;
  return items.filter((s) => skillHaystack(s).includes(q));
}

function formatSkill(item, installBySlug, site) {
  const agents = {};
  for (const key of AGENT_KEYS) {
    const st = item.agents?.[key] || "not_applicable";
    agents[key] = {
      name: AGENT_NAMES[key],
      status: st,
      label: labelStatus(st),
    };
  }
  const install = installBySlug[item.slug] || {};
  const install_commands = {};
  for (const key of AGENT_KEYS) {
    if (install[key]) install_commands[key] = install[key];
  }
  return {
    slug: item.slug,
    name: item.name,
    category: item.category,
    kind: item.kind,
    url: item.url || `${site}/skills/${item.slug}/`,
    badge_url: item.badge_url || null,
    repo_url: item.repo_url || null,
    pass_count: item.pass_count,
    tested_count: item.tested_count,
    needs_key_count: item.needs_key_count,
    pass_rate: passRate(item.pass_count, item.tested_count),
    agents,
    install_commands,
    install_command:
      install_commands.claude_code ||
      install_commands.cursor ||
      install_commands.codex ||
      install_commands.grok_build ||
      install_commands.pi ||
      null,
  };
}

async function checkSkill(args) {
  const query = args.query || args.slug || args.name;
  if (!query || !String(query).trim()) {
    return toolText({ error: "Provide query, slug, or name." }, true);
  }
  const { summary, skills, installBySlug } = await loadCatalog();
  const items = skills.items || [];
  const matches = findSkills(items, query);
  const site = siteUrlFrom(summary);
  if (!matches.length) {
    return toolText(
      {
        found: false,
        query: String(query),
        run_date: skills.run_date || summary.run_date,
        message: `No SkillMaxx add-on matched ${JSON.stringify(String(query))}.`,
      },
      true
    );
  }
  const best = formatSkill(matches[0], installBySlug, site);
  return toolText({
    found: true,
    query: String(query),
    run_date: skills.run_date || summary.run_date,
    match_count: matches.length,
    skill: best,
    alternatives: matches.slice(1, 6).map((s) => ({
      slug: s.slug,
      name: s.name,
      url: s.url,
      pass_count: s.pass_count,
      tested_count: s.tested_count,
    })),
    note: "needs_key means Requires API key / OAuth. That result is auth-gated, not a failed install.",
  });
}

async function searchSkills(args) {
  const { summary, skills, installBySlug } = await loadCatalog();
  const site = siteUrlFrom(summary);
  const query = String(args.query || "").trim().toLowerCase();
  const agent = normalizeAgent(args.agent);
  if (args.agent && !agent) {
    return toolText({ error: `Unknown agent ${JSON.stringify(args.agent)}. Use claude-code, codex, cursor, grok-build, or pi.` }, true);
  }
  const status = normalizeStatus(args.status);
  if (args.status && status !== "passed" && status !== "needs_key" && status !== "failed") {
    return toolText({ error: `Unknown status ${JSON.stringify(args.status)}. Use pass or needs_key.` }, true);
  }
  const category = String(args.category || "").trim().toLowerCase();
  let limit = Number.parseInt(args.limit, 10);
  if (!Number.isFinite(limit) || limit <= 0) limit = 10;
  if (limit > 50) limit = 50;

  let items = [...(skills.items || [])];
  if (query) items = items.filter((s) => skillHaystack(s).includes(query));
  if (category) items = items.filter((s) => String(s.category || "").toLowerCase() === category || String(s.category || "").toLowerCase().includes(category));
  if (agent && status) {
    items = items.filter((s) => s.agents?.[agent] === status);
  } else if (agent) {
    items = items.filter((s) => s.agents?.[agent] && s.agents[agent] !== "not_applicable");
  } else if (status === "passed") {
    items = items.filter((s) => s.pass_count > 0);
  } else if (status === "needs_key") {
    items = items.filter((s) => s.needs_key_count > 0);
  } else if (status === "failed") {
    items = items.filter((s) => AGENT_KEYS.some((k) => s.agents?.[k] === "failed"));
  }

  items.sort((a, b) => {
    const ar = passRate(a.pass_count, a.tested_count);
    const br = passRate(b.pass_count, b.tested_count);
    return br - ar || b.pass_count - a.pass_count || String(a.name).localeCompare(String(b.name), "en", { sensitivity: "base" });
  });

  const matches = items.slice(0, limit).map((s) => {
    const row = formatSkill(s, installBySlug, site);
    return {
      slug: row.slug,
      name: row.name,
      category: row.category,
      kind: row.kind,
      url: row.url,
      pass_count: row.pass_count,
      tested_count: row.tested_count,
      needs_key_count: row.needs_key_count,
      pass_rate: row.pass_rate,
      agents: Object.fromEntries(AGENT_KEYS.map((k) => [k, row.agents[k].label])),
    };
  });

  return toolText({
    run_date: skills.run_date || summary.run_date,
    catalog_count: skills.count || (skills.items || []).length,
    filters: { query: query || null, agent: agent, status: status, category: category || null, limit },
    match_count: items.length,
    returned: matches.length,
    matches,
    note: "needs_key means Requires API key / OAuth. That result is auth-gated, not a failed install.",
  });
}

async function compareAgents() {
  const { summary, agents } = await loadCatalog();
  const site = siteUrlFrom(summary);
  const rows = [...(agents.agents || [])].map((a) => ({
    key: a.key,
    slug: String(a.key || "").replace(/_/g, "-"),
    name: a.name,
    tested: a.tested,
    passed: a.passed,
    needs_key: a.needs_key,
    needs_key_label: "Requires API key / OAuth",
    failed: a.failed,
    pass_rate: a.pass_rate,
    top_passing: a.top_passing || [],
  }));
  rows.sort((a, b) => b.pass_rate - a.pass_rate || b.passed - a.passed || a.name.localeCompare(b.name));
  const leaderboard = rows.map((row, i) => ({ rank: i + 1, ...row }));
  return toolText({
    run_date: agents.run_date || summary.run_date,
    report_url: `${site}/reports/latest/`,
    compare_url: `${site}/compare/agents/`,
    totals: summary.totals || null,
    leaderboard,
    summary_agents: summary.agents || null,
  });
}

async function nightlySummary() {
  const { summary } = await loadCatalog();
  const site = siteUrlFrom(summary);
  const date = summary.run_date;
  return toolText({
    run_date: date,
    run_at: summary.run_at || null,
    totals: {
      addons: summary.totals?.addons ?? null,
      tested: summary.totals?.installs_tested ?? null,
      passed: summary.totals?.passed ?? null,
      needs_key: summary.totals?.needs_key ?? null,
      needs_key_label: "Requires API key / OAuth",
      failed: summary.totals?.failed ?? null,
    },
    agents: summary.agents || null,
    report_url: date ? `${site}/reports/${date}/` : `${site}/reports/latest/`,
    latest_report_url: `${site}/reports/latest/`,
    api: {
      summary: `${API_BASE}/api/summary.json`,
      skills: `${API_BASE}/api/skills.json`,
      agents: `${API_BASE}/api/agents.json`,
      docs: `${site}/api/`,
      mcp: `${site}/mcp/`,
    },
  });
}

async function callTool(name, args) {
  const a = args && typeof args === "object" ? args : {};
  if (name === "check_skill") return checkSkill(a);
  if (name === "search_verified_skills") return searchSkills(a);
  if (name === "compare_agents") return compareAgents();
  if (name === "get_nightly_summary") return nightlySummary();
  return toolText({ error: `Unknown tool ${JSON.stringify(name)}` }, true);
}

function negotiateProtocol(requested) {
  if (requested && PROTOCOL_VERSIONS.includes(requested)) return requested;
  return DEFAULT_PROTOCOL;
}

async function handleMessage(msg) {
  if (!msg || typeof msg !== "object") return;
  const { id, method, params } = msg;
  const isNotification = id === undefined || id === null;

  if (method === "notifications/initialized" || method === "initialized") {
    initialized = true;
    return;
  }
  if (method === "notifications/cancelled") return;

  if (isNotification) return;

  try {
    if (method === "initialize") {
      initialized = false;
      rpcResult(id, {
        protocolVersion: negotiateProtocol(params?.protocolVersion),
        capabilities: { tools: { listChanged: false } },
        serverInfo: { name: SERVER_NAME, version: SERVER_VERSION },
        instructions:
          "Read-only SkillMaxx nightly install-test results. Auth-gated results are labeled Requires API key / OAuth, never Failed. No API key is required.",
      });
      return;
    }
    if (method === "ping") {
      rpcResult(id, {});
      return;
    }
    if (method === "tools/list") {
      rpcResult(id, { tools: TOOLS });
      return;
    }
    if (method === "tools/call") {
      const name = params?.name;
      const result = await callTool(name, params?.arguments || {});
      rpcResult(id, result);
      return;
    }
    rpcError(id, -32601, `Method not found: ${method}`);
  } catch (err) {
    log("handler error:", err && err.stack ? err.stack : err);
    if (method === "tools/call") {
      rpcResult(id, toolText({ error: err.message || String(err) }, true));
    } else {
      rpcError(id, -32603, err.message || "Internal error");
    }
  }
}

function tryParseMessages() {
  while (buffer.length) {
    const headerEnd = buffer.indexOf("\r\n\r\n");
    const looksLikeHeader = /^content-length:/i.test(buffer.slice(0, Math.min(buffer.length, 32)).toString("utf8"));
    if (looksLikeHeader) {
      if (headerEnd === -1) return;
      const header = buffer.slice(0, headerEnd).toString("utf8");
      const match = header.match(/content-length:\s*(\d+)/i);
      if (!match) {
        buffer = buffer.slice(headerEnd + 4);
        continue;
      }
      const len = Number(match[1]);
      const start = headerEnd + 4;
      if (buffer.length < start + len) return;
      const body = buffer.slice(start, start + len).toString("utf8");
      buffer = buffer.slice(start + len);
      useContentLength = true;
      dispatchRaw(body);
      continue;
    }

    const nl = buffer.indexOf("\n");
    if (nl === -1) return;
    const line = buffer.slice(0, nl).toString("utf8").replace(/\r$/, "").trim();
    buffer = buffer.slice(nl + 1);
    if (!line) continue;
    dispatchRaw(line);
  }
}

function dispatchRaw(raw) {
  let msg;
  try {
    msg = JSON.parse(raw);
  } catch (err) {
    rpcError(null, -32700, "Parse error");
    return;
  }
  Promise.resolve(handleMessage(msg)).catch((err) => {
    log("dispatch error:", err && err.stack ? err.stack : err);
  });
}

stdin.on("data", (chunk) => {
  buffer = Buffer.concat([buffer, chunk]);
  tryParseMessages();
});
stdin.on("end", () => {
  if (buffer.length) tryParseMessages();
});
stdin.resume();

export {
  TOOLS,
  checkSkill,
  searchSkills,
  compareAgents,
  nightlySummary,
  loadCatalog,
  cache,
  API_BASE,
};
