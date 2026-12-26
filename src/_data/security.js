// Build-time snapshot for /security/. Every count comes from latestRows.json
// and the catalog. needs_key stays Requires API key / OAuth, never Failed.
import fs from "fs";
import skills from "./skills.js";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };

const fmt = d => {
  if (!d) return "";
  const [y, m, dd] = d.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, dd)).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
};

const date = LR.date;
const dateLabel = fmt(date);
const rows = LR.rows || [];
const byKey = {};
for (const r of rows) byKey[`${r.s}|${r.a}`] = r.st;

const statusOf = (slug, agent) => byKey[`${slug}|${agent}`] || null;
const byName = (x, y) => x.name.replace(/^@/, "").localeCompare(y.name.replace(/^@/, ""), "en", { sensitivity: "base" });

const installs = rows.length;
const passInstalls = rows.filter(r => r.st === "pass").length;
const needsKeyInstalls = rows.filter(r => r.st === "needs_key").length;
const failInstalls = rows.filter(r => r.st !== "pass" && r.st !== "needs_key").length;

const tested = skills.filter(s => A.some(a => statusOf(s.slug, a)));
const addonsTested = tested.length;
const catalog = skills.length;

const keyed = s => A.some(a => statusOf(s.slug, a) === "needs_key");
const passedAnywhere = s => A.some(a => statusOf(s.slug, a) === "pass");
const failedAnywhere = s => A.some(a => {
  const st = statusOf(s.slug, a);
  return st && st !== "pass" && st !== "needs_key";
});

const zeroConfigItems = tested.filter(s => passedAnywhere(s) && !keyed(s)).sort(byName);
const needsKeyItems = tested.filter(keyed).sort(byName).map(s => ({
  slug: s.slug,
  name: s.name,
  url: `/skills/${s.slug}/`,
  cells: A.map(a => {
    const st = statusOf(s.slug, a);
    return { agent: a, name: NAME[a], st };
  }).filter(c => c.st)
}));
const failItems = tested.filter(failedAnywhere);

const catalogLite = tested.map(s => {
  const agents = {};
  let pass_count = 0, tested_count = 0, needs_key_count = 0;
  for (const a of A) {
    const st = statusOf(s.slug, a);
    if (!st) {
      agents[a] = "not_applicable";
      continue;
    }
    tested_count++;
    if (st === "pass") { agents[a] = "passed"; pass_count++; }
    else if (st === "needs_key") { agents[a] = "needs_key"; needs_key_count++; }
    else agents[a] = "failed";
  }
  return {
    slug: s.slug,
    name: s.name,
    url: `/skills/${s.slug}/`,
    repo_url: (s.meta && s.meta.repo) || s.source_url || null,
    pass_count,
    tested_count,
    needs_key_count,
    agents
  };
});

const checks = [
  {
    group: "credentials",
    groupLabel: "Credential & Secret Hygiene",
    items: [
      { id: "env-store", label: "Secrets live in .env or the agent env block, not in a committed config file." },
      { id: "least-privilege", label: "API keys use least-privilege scopes. Read-only is enough when the add-on only looks up data." },
      { id: "oauth-vs-static", label: "OAuth is preferred when the vendor offers it. Any static key is scoped, rotatable, and not a production admin token." },
      { id: "test-key-first", label: "A throwaway or test key is used on first start. Production credentials wait until the process matches the docs." }
    ]
  },
  {
    group: "transport",
    groupLabel: "Transport & Execution Surface",
    items: [
      { id: "transport-id", label: "The transport is identified: local stdio process, or remote Streamable HTTP / SSE." },
      { id: "remote-boundary", label: "A remote HTTP or SSE server is treated as sending prompts and tool results off this machine." },
      { id: "pin-versions", label: "Package versions are pinned. Floating latest is not used on a machine that holds credentials." },
      { id: "min-reach", label: "The process starts with the minimum filesystem, shell, and network reach the job needs." }
    ]
  },
  {
    group: "install",
    groupLabel: "Install & Maintainer Verification",
    items: [
      { id: "repo-owner", label: "Repo ownership and the source URL match the vendor, official marketplace, or a listing you already trust." },
      { id: "nightly-pass", label: "Last night's SkillMaxx install result is checked for the agents this team actually runs." },
      { id: "amber-not-fail", label: "Requires API key / OAuth is treated as amber auth, not as a red Failed install." },
      { id: "sandbox-first", label: "A keyless sandbox install is done before production credentials are added to the agent." }
    ]
  }
];

const checkCount = checks.reduce((n, g) => n + g.items.length, 0);
const itemListElements = [];
let pos = 0;
for (const g of checks) {
  for (const item of g.items) {
    pos += 1;
    itemListElements.push({ "@type": "ListItem", position: pos, name: item.label });
  }
}

export default {
  date,
  dateLabel,
  catalog,
  addonsTested,
  installs,
  passInstalls,
  needsKeyInstalls,
  failInstalls,
  zeroConfig: zeroConfigItems.length,
  needsKeyAddons: needsKeyItems.length,
  failAddons: failItems.length,
  needsKeyItems,
  catalogLite,
  checks,
  checkCount,
  itemListLd: {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: "MCP pre-install security and auth checklist",
    numberOfItems: checkCount,
    itemListElement: itemListElements
  }
};
