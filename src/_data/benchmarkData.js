// Leaderboard + 2026 benchmark figures from live nightly snapshots.
// Current statuses come from latestRows.json (same source as /reports/latest/).
// History, 7-day risers, and failure logs come from testing/results/*.json.
// needs_key is auth-gated and is never counted as Failed. Nothing here is invented.
import fs from "fs";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const RESULTS_DIR = new URL("../../testing/results/", import.meta.url);
const SKILLS = rd("../../data/skills.json") || { items: [] };
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const SITE_URL = (process.env.SITE_URL || "https://grandpajackai.github.io/skillmaxx").replace(/\/$/, "");
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const COLOR = { claude_code: "#D97757", codex: "#9CA3AF", grok_build: "#EDEDEF", cursor: "#60A5FA", pi: "#A78BFA" };
const AUTH = /(api[_ -]?key|access[_ ]token|_token\b|\btoken (is )?(required|missing|not set)|environment variables?\b.{0,40}(not set|required|missing)|(missing|invalid) (required )?environment|is not set|credentials?\b|unauthori[sz]ed|\b401\b|\b403\b|personal access token|needs authentication|requires[_ ]authentication|requires authentication|authenticate via oauth|\boauth\b|mcp login|please run:.{0,40}login|login required|sign[- ]?in required|auth required|no .{0,80}(api[_ -]?)?token|missing api key)/i;
const NAMES = Object.fromEntries((SKILLS.items || []).map(s => [s.slug, s.name]));
const nm = s => NAMES[s] || s;
const rate = (pass, judged) => judged ? Math.round(pass * 1000 / judged) / 10 : 0;
const logText = r => ((r && r.log) || "") + "\n" + ((r && r.first_log) || "");
const authLog = t => AUTH.test(t || "");
const byName = (x, y) => x.name.localeCompare(y.name, "en", { sensitivity: "base" }) || x.slug.localeCompare(y.slug);
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

function addDays(iso, n) {
  const [y, m, d] = String(iso).split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d + n)).toISOString().slice(0, 10);
}

function loadRuns() {
  let files = [];
  try { files = fs.readdirSync(RESULTS_DIR).filter(x => /^\d{4}-\d{2}-\d{2}\.json$/.test(x)).sort(); } catch {}
  return files.map(f => {
    const run = JSON.parse(fs.readFileSync(new URL(f, RESULTS_DIR)));
    return { file: f, date: (run.run_at || f).slice(0, 10), run };
  });
}

function keyedSlugs(results) {
  const out = new Set();
  for (const r of results || []) {
    if (r.status === "needs_key" || (r.status !== "pass" && authLog(logText(r)))) out.add(r.slug);
  }
  return out;
}

function classifySnapshot(run, prev) {
  const keys = keyedSlugs(run.results);
  if (prev) for (const s of keyedSlugs(prev.results)) keys.add(s);
  const rows = {};
  for (const r of run.results || []) {
    let st = "fail";
    if (r.status === "pass") st = "pass";
    else if (r.status === "needs_key" || keys.has(r.slug)) st = "needs_key";
    rows[`${r.slug}|${r.agent}`] = { slug: r.slug, agent: r.agent, st, log: logText(r) };
  }
  return rows;
}

function pickWeekAgo(runs, latestDate) {
  if (!runs.length || !latestDate) return null;
  const target = addDays(latestDate, -7);
  const exact = runs.find(r => r.date === target);
  if (exact) return exact;
  const onOrBefore = [...runs].reverse().find(r => r.date <= target);
  return onOrBefore || runs[0];
}

function failCategory(log) {
  const text = String(log || "");
  if (/\bEACCES\b|permission denied/i.test(text)) return { id: "permission", label: "Permission denied" };
  if (/MODULE_NOT_FOUND|Cannot find package|Cannot find module|\bENOENT\b|command not found|executable not found|not found on PATH|FileNotFoundError|spawn \S+ ENOENT|npx: not found|uvx: not found|node: not found/i.test(text)) {
    return { id: "missing_command", label: "Missing command or module" };
  }
  if (/invalid json|unexpected token|json\.parse|toml parse error|invalid toml|syntax error/i.test(text)) {
    return { id: "syntax", label: "Invalid config or syntax" };
  }
  if (/\b404\b|\b429\b|rate limit|ENOTFOUND|ECONNREFUSED|getaddrinfo|npm err! 404|registry\.npmjs/i.test(text)) {
    return { id: "network", label: "Network or registry error" };
  }
  if (/TIMEOUT after 300s|timed out|connection timed out|no response within|MCP request timed out/i.test(text)) {
    return { id: "timeout", label: "Timeout / hung handshake" };
  }
  if (/connection closed|CONNECTION_CLOSED|handshake failed|PROBE FAIL|tools\/list failed|Transport closed|Failed to list tools|Failed to connect|CONNECTION_/i.test(text)) {
    return { id: "mcp_stdio", label: "MCP connect or tools/list failed" };
  }
  if (/no marketplace plugin|not found in ["'].*marketplace|plugin ".+" not found|no plugins found in the source/i.test(text)) {
    return { id: "marketplace", label: "Plugin missing from marketplace" };
  }
  if (/failed \(codemode/i.test(text)) return { id: "mcp_load", label: "Agent MCP health check failed" };
  if (/\$ verify:/i.test(text)) return { id: "not_listed", label: "Installed, but the agent did not list it" };
  return { id: "other", label: "Other install or load failure" };
}

function agentPills(agents) {
  return A.filter(a => agents[a]).map(a => ({
    key: a,
    name: NAME[a],
    st: agents[a],
    label: agents[a] === "pass" ? "Passed" : agents[a] === "needs_key" ? "Requires API key / OAuth" : "Failed"
  }));
}

function badgeMarkdown(slug) {
  return `[![SkillMaxx](${SITE_URL}/badges/${slug}.svg)](${SITE_URL}/skills/${slug}/)`;
}

function rowFrom(slug, agents) {
  const tested = A.filter(a => agents[a]);
  const passAgents = tested.filter(a => agents[a] === "pass");
  const keyAgents = tested.filter(a => agents[a] === "needs_key");
  const failAgents = tested.filter(a => agents[a] !== "pass" && agents[a] !== "needs_key");
  const name = nm(slug);
  return {
    slug,
    name,
    url: `/skills/${slug}/`,
    badge_url: `/badges/${slug}.svg`,
    badge_md: badgeMarkdown(slug),
    search: `${name} ${slug}`.toLowerCase(),
    tested: tested.length,
    pass_count: passAgents.length,
    needs_key_count: keyAgents.length,
    fail_count: failAgents.length,
    gold: tested.length > 0 && passAgents.length === tested.length,
    agents,
    pills: agentPills(agents),
    pass_agents: passAgents.map(a => NAME[a]),
    key_agents: keyAgents.map(a => NAME[a])
  };
}

function barChart({ id, title, rows, valueKey, max, unit, colorFor }) {
  // Stack the label above each bar so long names and exact values stay inside
  // the viewBox on desktop and on a 390px phone.
  const W = 400, rowH = 54, T = 6, L = 4, R = 4, B = 6;
  const H = T + B + rows.length * rowH;
  const valueW = 128;
  const inner = W - L - R - valueW;
  const parts = [
    `<svg class="bm-svg" viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-labelledby="${id}-title ${id}-desc" xmlns="http://www.w3.org/2000/svg">`,
    `<title id="${id}-title">${esc(title)}</title>`,
    `<desc id="${id}-desc">${esc(title)}. ${rows.map(r => `${r.label}: ${r.display != null ? r.display : r[valueKey]}${unit || ""}`).join("; ")}.</desc>`
  ];
  rows.forEach((r, i) => {
    const y = T + i * rowH;
    const v = Number(r[valueKey]) || 0;
    const w = max ? Math.max(v > 0 ? 3 : 0, inner * (v / max)) : 0;
    const fill = colorFor ? colorFor(r) : "#C6F432";
    const value = `${r.display != null ? r.display : v}${unit || ""}`;
    parts.push(`<text x="${L}" y="${y + 16}" fill="#EDEDEF" font-size="13">${esc(r.label)}</text>`);
    parts.push(`<rect x="${L}" y="${y + 24}" width="${inner}" height="18" rx="6" fill="rgba(255,255,255,.06)"/>`);
    parts.push(`<rect x="${L}" y="${y + 24}" width="${w.toFixed(1)}" height="18" rx="6" fill="${fill}"/>`);
    parts.push(`<text x="${W - R}" y="${y + 38}" text-anchor="end" fill="#C6F432" font-size="12" font-family="JetBrains Mono, ui-monospace, monospace">${esc(value)}</text>`);
  });
  parts.push("</svg>");
  return parts.join("");
}

const runs = loadRuns();
const latestRun = runs[runs.length - 1] || null;
const priorRun = runs.length > 1 ? runs[runs.length - 2] : null;
const firstRun = runs[0] || null;
const runDate = LR.date || latestRun?.date || null;
const weekRun = pickWeekAgo(runs, runDate);

const latestAgents = {};
for (const r of LR.rows || []) {
  (latestAgents[r.s] ||= {})[r.a] = r.st === "pass" ? "pass" : r.st === "needs_key" ? "needs_key" : "fail";
}

const catalog = Object.keys(latestAgents).map(slug => rowFrom(slug, latestAgents[slug]))
  .sort((a, b) => b.pass_count - a.pass_count || b.tested - a.tested || byName(a, b));

const gold = catalog.filter(x => x.gold)
  .sort((a, b) => b.tested - a.tested || byName(a, b))
  .map((x, i) => ({ ...x, rank: i + 1 }));

const champions = catalog.filter(x => x.pass_count >= 4 && x.pass_count <= 5)
  .sort((a, b) => b.pass_count - a.pass_count || b.tested - a.tested || byName(a, b))
  .map((x, i) => ({ ...x, rank: i + 1 }));

const authGated = catalog.filter(x => x.needs_key_count > 0)
  .sort((a, b) => b.needs_key_count - a.needs_key_count || byName(a, b))
  .map((x, i) => ({ ...x, rank: i + 1 }));

const weekIdx = weekRun ? runs.findIndex(r => r.date === weekRun.date) : -1;
const weekRows = weekRun ? classifySnapshot(weekRun.run, weekIdx > 0 ? runs[weekIdx - 1].run : null) : {};
const weekPass = {};
for (const row of Object.values(weekRows)) {
  if (row.st === "pass") weekPass[row.slug] = (weekPass[row.slug] || 0) + 1;
}

const risers = catalog.map(x => {
  const prev = weekPass[x.slug] || 0;
  const gained = x.pass_count - prev;
  return { ...x, prev_pass_count: prev, gained };
}).filter(x => x.gained > 0)
  .sort((a, b) => b.gained - a.gained || b.pass_count - a.pass_count || byName(a, b))
  .map((x, i) => ({ ...x, rank: i + 1 }));

const installs = (LR.rows || []).length;
const passed = (LR.rows || []).filter(r => r.st === "pass").length;
const needs_key = (LR.rows || []).filter(r => r.st === "needs_key").length;
const failed = installs - passed - needs_key;
const judged = installs - needs_key;
const addons = new Set((LR.rows || []).map(r => r.s)).size;

const agents = A.map(a => {
  const mine = (LR.rows || []).filter(r => r.a === a);
  const ap = mine.filter(r => r.st === "pass").length;
  const ank = mine.filter(r => r.st === "needs_key").length;
  const af = mine.length - ap - ank;
  const aj = mine.length - ank;
  return {
    key: a,
    name: NAME[a],
    color: COLOR[a],
    tested: mine.length,
    pass: ap,
    needs_key: ank,
    failed: af,
    judged: aj,
    pass_rate: rate(ap, aj),
    label: NAME[a],
    display: `${rate(ap, aj)}% (${ap}/${aj})`
  };
});

const latestLogs = {};
if (latestRun) {
  for (const r of latestRun.run.results || []) latestLogs[`${r.slug}|${r.agent}`] = logText(r);
}
const failCounts = {};
for (const r of LR.rows || []) {
  if (r.st === "pass" || r.st === "needs_key") continue;
  const cat = failCategory(latestLogs[`${r.s}|${r.a}`] || "");
  failCounts[cat.id] ||= { id: cat.id, label: cat.label, count: 0 };
  failCounts[cat.id].count++;
}
const failureCats = Object.values(failCounts).sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));

const statusRows = [
  { id: "pass", label: "Passing", count: passed, display: String(passed), color: "#3FB950" },
  { id: "needs_key", label: "Requires API key / OAuth", count: needs_key, display: String(needs_key), color: "#D29922" },
  { id: "fail", label: "Failed", count: failed, display: String(failed), color: "#DA3633" }
];

const kpis = {
  addons,
  installs,
  passed,
  needs_key,
  failed,
  judged,
  pass_rate: rate(passed, judged),
  run_date: runDate,
  run_at: latestRun?.run.run_at || null,
  history_runs: runs.length,
  first_date: firstRun?.date || null,
  week_date: weekRun?.date || null,
  gold: gold.length,
  champions: champions.length,
  auth_addons: authGated.length,
  risers: risers.length
};

const versions = latestRun?.run.versions || {};
const sandbox = latestRun?.run.sandbox || "fresh isolated sandbox, no credentials";

const agentBarSvg = barChart({
  id: "agent-pass",
  title: "Judged pass rate by agent",
  rows: agents,
  valueKey: "pass_rate",
  max: 100,
  unit: "",
  colorFor: r => r.color
});
const statusSvg = barChart({
  id: "status-tax",
  title: "Nightly install status taxonomy",
  rows: statusRows,
  valueKey: "count",
  max: Math.max(installs, 1),
  unit: "",
  colorFor: r => r.color
});
const failSvg = barChart({
  id: "fail-tax",
  title: "Top failure categories from nightly logs",
  rows: failureCats.map(c => ({ ...c, display: String(c.count) })),
  valueKey: "count",
  max: Math.max(...failureCats.map(c => c.count), 1),
  unit: "",
  colorFor: () => "#F87171"
});

const leaderboardDesc = `Nightly SkillMaxx reliability leaderboard from the ${runDate} run: gold-standard add-ons, cross-agent champions, auth-gated tools, and 7-day risers.`;
const benchmarkDesc = `Citeable ${runDate} SkillMaxx benchmark: ${addons} add-ons, ${installs} nightly install checks, ${kpis.pass_rate}% judged pass rate across Claude Code, Codex, Grok Build, Cursor, and Pi.`;

const citeUrl = SITE_URL + "/benchmarks/";
const citations = {
  markdown: `[SkillMaxx 2026 AI Agent Ecosystem Benchmark](${citeUrl})`,
  plain: `SkillMaxx. (2026). 2026 AI Agent Ecosystem Benchmark. Nightly install-test results as of ${runDate}. ${citeUrl}`,
  bibtex: `@techreport{skillmaxx2026benchmark,\n  title        = {2026 AI Agent Ecosystem Benchmark},\n  author       = {{SkillMaxx}},\n  year         = {2026},\n  url          = {${citeUrl}},\n  note         = {Nightly install-test results as of ${runDate}; ${addons} add-ons, ${installs} checks}\n}`
};

const datasetLd = {
  "@context": "https://schema.org",
  "@type": "Dataset",
  name: "SkillMaxx 2026 AI Agent Ecosystem Benchmark",
  description: benchmarkDesc,
  url: citeUrl,
  dateModified: runDate,
  temporalCoverage: firstRun && runDate ? `${firstRun.date}/${runDate}` : undefined,
  creator: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  publisher: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  isAccessibleForFree: true,
  measurementTechnique: "Real install of each add-on in the agent's CLI inside a clean sandbox with no credentials, re-run nightly. needs_key means the sandbox stopped at authentication.",
  variableMeasured: ["addons_tested", "install_checks", "pass_rate", "needs_key", "failed", "agent_pass_rate"],
  distribution: [
    { "@type": "DataDownload", encodingFormat: "application/json", contentUrl: SITE_URL + "/api/summary.json" },
    { "@type": "DataDownload", encodingFormat: "application/json", contentUrl: SITE_URL + "/api/trends.json" }
  ]
};
const reportLd = {
  "@context": "https://schema.org",
  "@type": "Report",
  name: "SkillMaxx 2026 AI Agent Ecosystem Benchmark",
  headline: "2026 AI Agent Ecosystem Benchmark",
  description: benchmarkDesc,
  url: citeUrl,
  datePublished: runDate,
  dateModified: runDate,
  author: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  publisher: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  isAccessibleForFree: true,
  about: "Nightly install reliability of agent skills, plugins, and MCP servers in Claude Code, Codex, Grok Build, Cursor, and Pi"
};
const crumbBench = {
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  itemListElement: [
    { "@type": "ListItem", position: 1, name: "SkillMaxx", item: SITE_URL + "/" },
    { "@type": "ListItem", position: 2, name: "Benchmarks", item: citeUrl }
  ]
};
const crumbLead = {
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  itemListElement: [
    { "@type": "ListItem", position: 1, name: "SkillMaxx", item: SITE_URL + "/" },
    { "@type": "ListItem", position: 2, name: "Leaderboard", item: SITE_URL + "/leaderboard/" }
  ]
};
const leadDatasetLd = {
  "@context": "https://schema.org",
  "@type": "Dataset",
  name: "SkillMaxx nightly reliability leaderboard",
  description: leaderboardDesc,
  url: SITE_URL + "/leaderboard/",
  dateModified: runDate,
  creator: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  publisher: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  isAccessibleForFree: true,
  distribution: { "@type": "DataDownload", encodingFormat: "application/json", contentUrl: SITE_URL + "/api/summary.json" }
};

export default {
  runDate,
  versions,
  sandbox,
  kpis,
  agents,
  gold,
  champions,
  authGated,
  risers,
  statusRows,
  failureCats,
  agentBarSvg,
  statusSvg,
  failSvg,
  citations,
  leaderboardTitle: "Nightly reliability leaderboard",
  leaderboardDesc,
  benchmarkTitle: "2026 AI Agent Ecosystem Benchmark",
  benchmarkDesc,
  datasetLd,
  reportLd,
  crumbBench,
  crumbLead,
  leadDatasetLd,
  historyRuns: runs.length,
  firstDate: firstRun?.date || null,
  weekDate: weekRun?.date || null,
  priorDate: priorRun?.date || null
};
