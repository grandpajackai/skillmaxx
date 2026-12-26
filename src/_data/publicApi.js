// Build-time payloads for the public static JSON API (/api/*.json).
// Numbers come from the latest nightly rows (latestRows.json) and the catalog
// (skills.js). Auth-gated results stay needs_key and are never labeled failed.
import fs from "fs";
import skills from "./skills.js";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const REPORTS = rd("./reports.json") || [];
const SITE_URL = (process.env.SITE_URL || "https://grandpajackai.github.io/skillmaxx").replace(/\/$/, "");
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const MCP = new Set(["mcp-server", "npm-mcp-package"]);
const TOP_N = 20;

const apiStatus = st => {
  if (st === "pass") return "passed";
  if (st === "needs_key") return "needs_key";
  if (!st) return "not_applicable";
  return "failed"; // broken, pending, flaky: install/load did not pass
};

const rate = (pass, tested) => tested ? Math.round(pass * 1000 / tested) / 10 : 0;
const abs = path => SITE_URL + path;
const cleanRepo = u => {
  if (!u) return null;
  let s = String(u).trim().replace(/^git\+/, "").replace(/\.git$/, "");
  return /^https?:\/\//.test(s) ? s : null;
};
const repoUrl = s => cleanRepo(s.meta && s.meta.repo) || cleanRepo(s.source_url && /github\.com\//.test(s.source_url) ? s.source_url : null);

const latest = REPORTS[0] || {};
const runDate = LR.date || latest.date || null;
const byKey = {};
for (const r of LR.rows || []) byKey[`${r.s}|${r.a}`] = r.st;

const skillRows = skills.map(s => {
  const agents = {};
  let pass_count = 0, tested_count = 0, needs_key_count = 0;
  for (const a of A) {
    const st = apiStatus(byKey[`${s.slug}|${a}`]);
    agents[a] = st;
    if (st !== "not_applicable") tested_count++;
    if (st === "passed") pass_count++;
    if (st === "needs_key") needs_key_count++;
  }
  return {
    slug: s.slug,
    name: s.name,
    category: s.category,
    kind: MCP.has(s.type) ? "mcp" : "skill",
    url: abs(`/skills/${s.slug}/`),
    badge_url: abs(`/badges/${s.slug}.svg`),
    repo_url: repoUrl(s),
    pass_count,
    tested_count,
    needs_key_count,
    agents
  };
}).filter(s => s.tested_count > 0);

const agentStats = A.map(a => {
  let tested = 0, passed = 0, needs_key = 0, failed = 0;
  const passing = [];
  for (const s of skillRows) {
    const st = s.agents[a];
    if (st === "not_applicable") continue;
    tested++;
    if (st === "passed") { passed++; passing.push(s); }
    else if (st === "needs_key") needs_key++;
    else failed++;
  }
  passing.sort((x, y) => y.pass_count - x.pass_count || x.name.localeCompare(y.name, "en", { sensitivity: "base" }));
  return {
    key: a,
    name: NAME[a],
    tested,
    passed,
    needs_key,
    failed,
    pass_rate: rate(passed, tested),
    top_passing: passing.slice(0, TOP_N).map(s => s.slug)
  };
});

const totals = {
  addons: skillRows.length,
  installs_tested: (LR.rows || []).length,
  passed: (LR.rows || []).filter(r => r.st === "pass").length,
  needs_key: (LR.rows || []).filter(r => r.st === "needs_key").length,
  failed: (LR.rows || []).filter(r => r.st !== "pass" && r.st !== "needs_key").length
};

const links = {
  docs: abs("/api/"),
  summary: abs("/api/summary.json"),
  skills: abs("/api/skills.json"),
  agents: abs("/api/agents.json"),
  llms: abs("/llms.txt"),
  feed: abs("/feed.xml"),
  trends: abs("/api/trends.json"),
  changelog: abs("/api/changelog.json")
};

const agentsByName = {};
for (const g of agentStats) {
  agentsByName[g.name] = {
    key: g.key,
    tested: g.tested,
    passed: g.passed,
    needs_key: g.needs_key,
    failed: g.failed,
    pass_rate: g.pass_rate
  };
}

const pageLd = {
  "@context": "https://schema.org",
  "@type": "WebPage",
  name: "SkillMaxx public JSON API",
  url: abs("/api/"),
  description: "Free static JSON API and RSS for SkillMaxx nightly install tests of agent skills, plugins and MCP servers. No key, updated nightly.",
  isAccessibleForFree: true,
  dateModified: runDate,
  publisher: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" }
};
const articleLd = {
  "@context": "https://schema.org",
  "@type": "TechArticle",
  headline: "SkillMaxx public JSON API",
  description: pageLd.description,
  url: abs("/api/"),
  dateModified: runDate,
  author: { "@type": "Organization", name: "SkillMaxx" },
  publisher: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  isAccessibleForFree: true
};

export default {
  runDate,
  runAt: latest.run_at || null,
  pageLd,
  articleLd,
  summary: {
    run_date: runDate,
    run_at: latest.run_at || null,
    totals,
    agents: agentsByName,
    links: {
      skills: links.skills,
      agents: links.agents,
      llms: links.llms,
      feed: links.feed,
      trends: links.trends,
      changelog: links.changelog,
      docs: links.docs
    }
  },
  skills: {
    run_date: runDate,
    count: skillRows.length,
    items: skillRows
  },
  agents: {
    run_date: runDate,
    agents: agentStats
  }
};
