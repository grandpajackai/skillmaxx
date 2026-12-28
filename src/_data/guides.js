// Build-time slices for /guides/ setup and troubleshooting pages.
// Every count comes from skills.js, latestRows.json and the error-decoder
// classification of last night's logs. needs_key stays auth-gated, never Failed.
import fs from "fs";
import skills from "./skills.js";
import errorDecoder from "./errorDecoder.js";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const SLUG = { claude_code: "claude-code", codex: "codex", grok_build: "grok-build", cursor: "cursor", pi: "pi" };
const MCP = new Set(["mcp-server", "npm-mcp-package"]);
const RUN = rd("../../testing/results/" + (LR.date || "") + ".json") || {};
const versions = RUN.versions || {};

const fmt = d => {
  if (!d) return "";
  const [y, m, dd] = d.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, dd)).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
};
const date = LR.date;
const dateLabel = fmt(date);
const st = {};
for (const r of LR.rows || []) st[`${r.s}|${r.a}`] = r.st;
const statusOf = (slug, agent) => st[`${slug}|${agent}`] || null;
const rateOf = (pass, tested) => (tested ? Math.round(pass * 1000 / tested) / 10 : 0);
const byName = (x, y) => x.name.replace(/^@/, "").localeCompare(y.name.replace(/^@/, ""), "en", { sensitivity: "base" });
const isKeyed = s => A.some(a => statusOf(s.slug, a) === "needs_key");
const passedAnywhere = s => A.some(a => statusOf(s.slug, a) === "pass");

const mcpSkills = skills.filter(s => MCP.has(s.type));
const agentsPassed = s => A.filter(a => statusOf(s.slug, a) === "pass").length;

const mcpStats = agent => {
  const by = { pass: [], needs_key: [], broken: [], pending: [], flaky: [] };
  for (const s of mcpSkills) {
    const v = statusOf(s.slug, agent);
    if (v && by[v]) by[v].push(s);
  }
  const tested = Object.values(by).reduce((n, x) => n + x.length, 0);
  const passItems = by.pass.slice().sort((x, y) => agentsPassed(y) - agentsPassed(x) || byName(x, y));
  return {
    tested,
    pass: by.pass.length,
    needsKey: by.needs_key.length,
    broken: by.broken.length,
    pending: by.pending.length + by.flaky.length,
    rate: rateOf(by.pass.length, tested),
    failing: tested - by.pass.length - by.needs_key.length,
    passItems,
    top: passItems.slice(0, 12),
    keyItems: by.needs_key.slice().sort(byName),
    brokenItems: by.broken.slice().sort(byName)
  };
};

const sliceStats = (agent, pred) => {
  const by = { pass: [], needs_key: [], broken: [], pending: [], flaky: [] };
  for (const s of skills) {
    if (!pred(s)) continue;
    const v = statusOf(s.slug, agent);
    if (v && by[v]) by[v].push(s);
  }
  const tested = Object.values(by).reduce((n, x) => n + x.length, 0);
  const passItems = by.pass.slice().sort((x, y) => agentsPassed(y) - agentsPassed(x) || byName(x, y));
  return {
    tested,
    pass: by.pass.length,
    needsKey: by.needs_key.length,
    broken: by.broken.length,
    pending: by.pending.length + by.flaky.length,
    failing: tested - by.pass.length - by.needs_key.length,
    rate: rateOf(by.pass.length, tested),
    passItems,
    top: passItems.slice(0, 12),
    keyItems: by.needs_key.slice().sort(byName),
    brokenItems: by.broken.slice().sort(byName)
  };
};

const SETUP = {
  claude_code: {
    config: ".mcp.json or claude mcp add",
    format: "JSON mcpServers",
    health: "claude mcp list says Connected",
    friction: "Project, user and local scopes. Secrets stay in env.",
    portable: "JSON mcpServers copies to Cursor and Pi with a path change."
  },
  cursor: {
    config: ".cursor/mcp.json or ~/.cursor/mcp.json",
    format: "JSON mcpServers",
    health: "cursor-agent mcp list says ready",
    friction: "Project vs global file. CLI has no plugin installer.",
    portable: "Same JSON mcpServers shape as Claude Code and Pi."
  },
  codex: {
    config: "~/.codex/config.toml or codex mcp add",
    format: "TOML [mcp_servers.name]",
    health: "codex mcp list shows enabled, then handshake",
    friction: "TOML, not JSON. CLI has no MCP health check without sign-in.",
    portable: "TOML tables do not paste into Claude, Cursor or Pi JSON."
  },
  grok_build: {
    config: "~/.grok/config.toml or grok mcp add",
    format: "TOML [mcp_servers.name]",
    health: "grok mcp doctor completes the handshake",
    friction: "User vs project TOML. Ambiguous plugin names need name@marketplace.",
    portable: "TOML is close to Codex, not to Claude or Cursor JSON."
  },
  pi: {
    config: "~/.pi/agent/mcp.json or pi mcp add",
    format: "JSON mcpServers",
    health: "pi mcp list says connected",
    friction: "Needs Pi 0.99+ built-in MCP. Project file waits on trust.",
    portable: "JSON mcpServers copies from Claude Code and Cursor."
  }
};

const zeroKeyPool = skills.filter(s => passedAnywhere(s) && !isKeyed(s) && A.some(a => statusOf(s.slug, a)));
const zeroKeyItems = zeroKeyPool.map(s => {
  const testedAgents = A.filter(a => statusOf(s.slug, a));
  const passedAgents = testedAgents.filter(a => statusOf(s.slug, a) === "pass");
  return {
    slug: s.slug,
    name: s.name,
    type: s.type,
    typeLabel: s.typeLabel,
    catLabel: s.catLabel,
    tested: testedAgents.length,
    passed: passedAgents.length,
    rate: rateOf(passedAgents.length, testedAgents.length),
    passNames: passedAgents.map(a => ({ claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" }[a]))
  };
}).sort((x, y) => y.passed - x.passed || y.rate - x.rate || byName(x, y));

const zeroKeyMcp = zeroKeyItems.filter(i => MCP.has(i.type));
const zeroKeySkills = zeroKeyItems.filter(i => i.type === "skill");
const zeroKeyPlugins = zeroKeyItems.filter(i => i.type === "plugin");

const patternById = Object.fromEntries((errorDecoder.patterns || []).map(p => [p.id, p]));
const failOrder = ["enoent", "auth", "timeout", "stdio", "module", "syntax", "network", "eacces"];
const failures = failOrder.map(id => patternById[id]).filter(Boolean).map(p => ({
  id: p.id,
  chip: p.chip,
  title: p.title,
  cause: p.cause,
  exampleCount: p.exampleCount || 0,
  examples: (p.examples || []).slice(0, 6)
}));

const grokMcp = mcpStats("grok_build");
const piMcp = mcpStats("pi");
const grokAgent = sliceStats("grok_build", () => true);
const piAgent = sliceStats("pi", () => true);
const piSkills = sliceStats("pi", s => s.type === "skill");
const grokZero = grokAgent.passItems.filter(s => statusOf(s.slug, "grok_build") === "pass").slice(0, 12);
const piZeroMcp = piMcp.passItems.slice(0, 12);
const piZeroSkills = piSkills.passItems.slice(0, 12);

const COMPARE_ORDER = ["claude_code", "cursor", "codex", "grok_build", "pi"];
const comparison = COMPARE_ORDER.map(a => {
  const all = sliceStats(a, () => true);
  const mcp = mcpStats(a);
  const skill = sliceStats(a, s => s.type === "skill");
  return {
    key: a,
    name: NAME[a],
    slug: SLUG[a],
    version: versions[a] || "",
    all,
    mcp,
    skill,
    setup: SETUP[a]
  };
});

export default {
  date,
  dateLabel,
  decoderDate: errorDecoder.date,
  versions,
  claudeMcp: mcpStats("claude_code"),
  cursorMcp: mcpStats("cursor"),
  codexMcp: mcpStats("codex"),
  grokMcp,
  piMcp,
  grokAgent,
  piAgent,
  piSkills,
  grokZero,
  piZeroMcp,
  piZeroSkills,
  comparison,
  zeroKey: {
    items: zeroKeyItems,
    mcp: zeroKeyMcp,
    skills: zeroKeySkills,
    plugins: zeroKeyPlugins,
    count: zeroKeyItems.length,
    mcpCount: zeroKeyMcp.length,
    skillCount: zeroKeySkills.length,
    pluginCount: zeroKeyPlugins.length
  },
  failures,
  failureById: Object.fromEntries(failures.map(f => [f.id, f]))
};
