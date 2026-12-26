// Build-time slices for /guides/ setup and troubleshooting pages.
// Every count comes from skills.js, latestRows.json and the error-decoder
// classification of last night's logs. needs_key stays auth-gated, never Failed.
import fs from "fs";
import skills from "./skills.js";
import errorDecoder from "./errorDecoder.js";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const MCP = new Set(["mcp-server", "npm-mcp-package"]);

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
    passItems,
    top: passItems.slice(0, 12),
    keyItems: by.needs_key.slice().sort(byName),
    brokenItems: by.broken.slice().sort(byName)
  };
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

export default {
  date,
  dateLabel,
  decoderDate: errorDecoder.date,
  claudeMcp: mcpStats("claude_code"),
  cursorMcp: mcpStats("cursor"),
  codexMcp: mcpStats("codex"),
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
