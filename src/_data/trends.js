// Historical reliability trends from the canonical nightly snapshots:
// testing/results/*.json (per-install rows) classified with the same auth-gated
// rules as testing/daily_report.py, cross-checked against src/_data/reports.json.
// needs_key is auth-gated, never counted as Failed. Nothing here is invented.
import fs from "fs";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const RESULTS_DIR = new URL("../../testing/results/", import.meta.url);
const REPORTS = rd("./reports.json") || [];
const SKILLS = rd("../../data/skills.json") || { items: [] };
const SITE_URL = (process.env.SITE_URL || "https://grandpajackai.github.io/skillmaxx").replace(/\/$/, "");
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const COLOR = { claude_code: "#D97757", codex: "#9CA3AF", grok_build: "#EDEDEF", cursor: "#60A5FA", pi: "#A78BFA" };
const AUTH = /(api[_ -]?key|access[_ ]token|_token\b|\btoken (is )?(required|missing|not set)|environment variables?\b.{0,40}(not set|required|missing)|(missing|invalid) (required )?environment|is not set|credentials?\b|unauthori[sz]ed|\b401\b|personal access token|needs authentication|requires[_ ]authentication|requires authentication|authenticate via oauth|\boauth\b|mcp login|please run:.{0,40}login|login required|sign[- ]?in required|auth required|no .{0,80}(api[_ -]?)?token)/i;
const NAMES = Object.fromEntries((SKILLS.items || []).map(s => [s.slug, s.name]));
const nm = s => NAMES[s] || s;
const rate = (pass, tested) => tested ? Math.round(pass * 1000 / tested) / 10 : 0;
const logText = r => ((r && r.log) || "") + "\n" + ((r && r.first_log) || "");
const authLog = t => AUTH.test(t || "");
const bucket = st => st === "pass" ? "pass" : st === "needs_key" ? "needs_key" : "fail";

function keyedSlugs(results) {
  const out = new Set();
  for (const r of results || []) {
    if (r.status === "needs_key" || (r.status !== "pass" && authLog(logText(r)))) out.add(r.slug);
  }
  return out;
}

function classifyRun(run, prev) {
  const keys = keyedSlugs(run.results);
  if (prev) for (const s of keyedSlugs(prev.results)) keys.add(s);
  const prevRaw = {};
  if (prev) for (const r of prev.results || []) prevRaw[`${r.slug}|${r.agent}`] = r.status;
  const rows = {};
  for (const r of run.results || []) {
    const k = `${r.slug}|${r.agent}`;
    let st = "pending";
    if (r.status === "pass") st = "pass";
    else if (r.status === "needs_key" || keys.has(r.slug)) st = "needs_key";
    else if (prevRaw[k] === "fail" || prevRaw[k] === "needs_key") st = "broken";
    rows[k] = { slug: r.slug, agent: r.agent, st };
  }
  return rows;
}

function loadRuns() {
  let files = [];
  try { files = fs.readdirSync(RESULTS_DIR).filter(x => /^\d{4}-\d{2}-\d{2}\.json$/.test(x)).sort(); } catch {}
  return files.map(f => {
    const run = JSON.parse(fs.readFileSync(new URL(f, RESULTS_DIR)));
    return { file: f, date: (run.run_at || f).slice(0, 10), run };
  });
}

function svgChart({ id, title, series, dates, area }) {
  const W = 920, H = 300, L = 48, R = 18, T = 18, B = 42;
  const vals = series.flatMap(s => s.values.filter(v => v != null));
  let lo = vals.length ? Math.min(...vals) : 0;
  let hi = vals.length ? Math.max(...vals) : 100;
  lo = Math.max(0, Math.floor(lo - 4));
  hi = Math.min(100, Math.ceil(hi + 2));
  if (hi <= lo) hi = lo + 1;
  const n = Math.max(dates.length, 1);
  const x = i => L + (W - L - R) * (n === 1 ? 0.5 : i / (n - 1));
  const y = v => T + (H - T - B) * (1 - (v - lo) / (hi - lo));
  const ticks = [lo, Math.round((lo + hi) / 2), hi];
  const labelEvery = Math.max(1, Math.ceil(n / 8));
  const parts = [
    `<svg class="trend-svg" viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-labelledby="${id}-title ${id}-desc" xmlns="http://www.w3.org/2000/svg">`,
    `<title id="${id}-title">${title}</title>`,
    `<desc id="${id}-desc">${title}. ${dates[0] || ""} to ${dates[dates.length - 1] || ""}. Pass rate is passes divided by installs we can judge without an API key.</desc>`,
    `<rect x="0" y="0" width="${W}" height="${H}" fill="transparent"/>`
  ];
  for (const t of ticks) {
    const yy = y(t).toFixed(1);
    parts.push(`<line x1="${L}" y1="${yy}" x2="${W - R}" y2="${yy}" stroke="rgba(255,255,255,.08)"/>`);
    parts.push(`<text x="${L - 8}" y="${(+yy + 4).toFixed(1)}" text-anchor="end" fill="#8A8F98" font-size="11">${t}%</text>`);
  }
  series.forEach((s, si) => {
    const pts = s.values.map((v, i) => v == null ? null : [x(i), y(v)]).filter(Boolean);
    if (!pts.length) return;
    const line = pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
    if (area && si === 0) {
      const base = y(lo).toFixed(1);
      parts.push(`<path class="trend-area" data-series="${s.key}" d="${line} L${pts[pts.length - 1][0].toFixed(1)},${base} L${pts[0][0].toFixed(1)},${base} Z" fill="${s.color}" fill-opacity=".16"/>`);
    }
    parts.push(`<path class="trend-line" data-series="${s.key}" d="${line}" fill="none" stroke="${s.color}" stroke-width="${area && si === 0 ? 2.6 : 2}" stroke-linejoin="round" stroke-linecap="round"/>`);
    pts.forEach((p, i) => {
      if (n > 20 && i !== 0 && i !== pts.length - 1 && i % labelEvery) return;
      parts.push(`<circle class="trend-dot" data-series="${s.key}" cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="3.2" fill="${s.color}"/>`);
    });
  });
  dates.forEach((d, i) => {
    if (i !== 0 && i !== n - 1 && i % labelEvery) return;
    parts.push(`<text x="${x(i).toFixed(1)}" y="${H - 14}" text-anchor="middle" fill="#8A8F98" font-size="11">${d.slice(5)}</text>`);
  });
  parts.push(`<line class="trend-hover" x1="0" y1="${T}" x2="0" y2="${H - B}" stroke="rgba(198,244,50,.55)" stroke-width="1" visibility="hidden"/>`);
  parts.push("</svg>");
  return parts.join("");
}

const runs = loadRuns();
const classified = runs.map((r, i) => classifyRun(r.run, i ? runs[i - 1].run : null));
const reportsByDate = Object.fromEntries(REPORTS.map(r => [r.date, r]));

const daily = runs.map((r, i) => {
  const rows = Object.values(classified[i]);
  const pass = rows.filter(x => x.st === "pass").length;
  const needs_key = rows.filter(x => x.st === "needs_key").length;
  const failed = rows.filter(x => x.st !== "pass" && x.st !== "needs_key").length;
  const total = rows.length;
  const addons = new Set(rows.map(x => x.slug)).size;
  const tested = total - needs_key;
  const pub = reportsByDate[r.date];
  const agents = {};
  for (const a of A) {
    const mine = rows.filter(x => x.agent === a);
    const ap = mine.filter(x => x.st === "pass").length;
    const ank = mine.filter(x => x.st === "needs_key").length;
    const af = mine.filter(x => x.st !== "pass" && x.st !== "needs_key").length;
    const at = mine.length - ank;
    agents[a] = { name: NAME[a], tested: mine.length, judged: at, pass: ap, needs_key: ank, failed: af, pass_rate: rate(ap, at) };
  }
  const point = {
    date: r.date,
    run_at: r.run.run_at || null,
    addons,
    total,
    tested,
    pass,
    needs_key,
    failed,
    pass_rate: rate(pass, tested),
    agents
  };
  if (pub && (pub.pass !== pass || pub.total !== total || pub.needs_key !== needs_key || pub.addons !== addons)) {
    point.report_mismatch = { pass: pub.pass, total: pub.total, needs_key: pub.needs_key, addons: pub.addons };
  }
  return point;
});

const dates = daily.map(d => d.date);
const latest = daily[daily.length - 1] || null;
const prior = daily.length > 1 ? daily[daily.length - 2] : null;
const first = daily[0] || null;
const weekAgo = daily.length > 7 ? daily[daily.length - 8] : first;

const agentSeries = {};
for (const a of A) {
  agentSeries[a] = {
    key: a,
    name: NAME[a],
    color: COLOR[a],
    series: daily.map(d => ({
      date: d.date,
      pass: d.agents[a].pass,
      needs_key: d.agents[a].needs_key,
      failed: d.agents[a].failed,
      tested: d.agents[a].tested,
      judged: d.agents[a].judged,
      pass_rate: d.agents[a].pass_rate
    }))
  };
}

// Longest consecutive 100% pass streaks: every install for that add-on passed that night.
const slugNights = {};
classified.forEach((rows, i) => {
  const by = {};
  for (const r of Object.values(rows)) (by[r.slug] ||= []).push(r.st);
  for (const [slug, sts] of Object.entries(by)) {
    (slugNights[slug] ||= []).push({ date: dates[i], ok: sts.length > 0 && sts.every(s => s === "pass"), agents: sts.length });
  }
});

const reliableAll = Object.entries(slugNights).map(([slug, seq]) => {
  let longest = 0, cur = 0, start = null, bestStart = null, bestEnd = null, curStart = null;
  for (const n of seq) {
    if (n.ok) {
      if (!cur) curStart = n.date;
      cur++;
      if (cur > longest) { longest = cur; bestStart = curStart; bestEnd = n.date; }
    } else cur = 0;
  }
  let current = 0;
  for (let i = seq.length - 1; i >= 0; i--) {
    if (!seq[i].ok) break;
    current++;
  }
  const last = seq[seq.length - 1];
  return {
    slug,
    name: nm(slug),
    url: `/skills/${slug}/`,
    longest_streak: longest,
    current_streak: current,
    streak_start: bestStart,
    streak_end: bestEnd,
    latest_agents: last ? last.agents : 0,
    latest_all_pass: !!(last && last.ok),
    nights_tested: seq.length
  };
}).filter(x => x.longest_streak > 0)
  .sort((a, b) => b.longest_streak - a.longest_streak || b.current_streak - a.current_streak || b.latest_agents - a.latest_agents || a.name.localeCompare(b.name, "en", { sensitivity: "base" }));

const longestStreak = reliableAll[0]?.longest_streak || 0;
const fullWindowPerfect = reliableAll.filter(x => x.longest_streak === daily.length).length;

function moversBetween(prevRows, curRows) {
  const newly_passing = [], newly_auth_gated = [], newly_failing = [];
  if (!prevRows || !curRows) return { newly_passing, newly_auth_gated, newly_failing };
  for (const [k, cur] of Object.entries(curRows)) {
    const prev = prevRows[k];
    if (!prev) continue;
    const a = bucket(prev.st), b = bucket(cur.st);
    if (a === b) continue;
    const item = { slug: cur.slug, name: nm(cur.slug), agent: cur.agent, agent_name: NAME[cur.agent], from: prev.st, to: cur.st, url: `/skills/${cur.slug}/` };
    if (b === "pass") newly_passing.push(item);
    else if (b === "needs_key") newly_auth_gated.push(item);
    else newly_failing.push(item);
  }
  const byName = (x, y) => x.name.localeCompare(y.name, "en", { sensitivity: "base" }) || x.agent.localeCompare(y.agent);
  newly_passing.sort(byName); newly_auth_gated.sort(byName); newly_failing.sort(byName);
  return { newly_passing, newly_auth_gated, newly_failing };
}

const movers = {
  latest_date: latest?.date || null,
  prior_date: prior?.date || null,
  ...moversBetween(classified[classified.length - 2], classified[classified.length - 1])
};

const kpis = {
  latest_run_date: latest?.date || null,
  latest_pass_rate: latest?.pass_rate ?? null,
  latest_pass: latest?.pass ?? null,
  latest_total: latest?.total ?? null,
  latest_tested: latest?.tested ?? null,
  latest_needs_key: latest?.needs_key ?? null,
  latest_failed: latest?.failed ?? null,
  latest_addons: latest?.addons ?? null,
  seven_night_date: weekAgo?.date || null,
  seven_night_pass_rate: weekAgo?.pass_rate ?? null,
  seven_night_delta: latest && weekAgo ? Math.round((latest.pass_rate - weekAgo.pass_rate) * 10) / 10 : null,
  window_first_date: first?.date || null,
  window_pass_rate: first?.pass_rate ?? null,
  window_delta: latest && first ? Math.round((latest.pass_rate - first.pass_rate) * 10) / 10 : null,
  catalog_first: first?.addons ?? null,
  catalog_latest: latest?.addons ?? null,
  catalog_growth: latest && first ? latest.addons - first.addons : null,
  longest_streak: longestStreak,
  full_window_perfect: fullWindowPerfect,
  runs: daily.length
};

const overallSvg = svgChart({
  id: "overall-trend",
  title: "Overall nightly install pass rate",
  dates,
  area: true,
  series: [{ key: "overall", color: "#C6F432", values: daily.map(d => d.pass_rate) }]
});
const agentSvg = svgChart({
  id: "agent-trend",
  title: "Per-agent nightly install pass rate",
  dates,
  area: false,
  series: A.map(a => ({ key: a, color: COLOR[a], values: daily.map(d => d.agents[a].pass_rate) }))
});

const desc = latest
  ? `Nightly SkillMaxx pass rates from ${first.date} to ${latest.date}: ${latest.pass_rate}% on the latest run, with per-agent trends, reliable add-ons, and factual movers.`
  : "Nightly SkillMaxx install-test pass rates, per-agent stability, reliable add-ons, and run-to-run movers.";

const datasetLd = {
  "@context": "https://schema.org",
  "@type": "Dataset",
  name: "SkillMaxx historical nightly install-test trends",
  description: desc,
  url: SITE_URL + "/trends/",
  dateModified: latest?.date || null,
  temporalCoverage: first && latest ? `${first.date}/${latest.date}` : undefined,
  creator: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  publisher: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  isAccessibleForFree: true,
  measurementTechnique: "Real install of each add-on in the agent's CLI inside a clean sandbox with no credentials, re-run nightly. needs_key means the sandbox stopped at authentication.",
  variableMeasured: ["pass_rate", "passed", "needs_key", "failed", "addons_tested"],
  distribution: {
    "@type": "DataDownload",
    encodingFormat: "application/json",
    contentUrl: SITE_URL + "/api/trends.json"
  }
};
const crumbLd = {
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  itemListElement: [
    { "@type": "ListItem", position: 1, name: "SkillMaxx", item: SITE_URL + "/" },
    { "@type": "ListItem", position: 2, name: "Trends", item: SITE_URL + "/trends/" }
  ]
};

const api = {
  run_date: latest?.date || null,
  prior_date: prior?.date || null,
  window: { first: first?.date || null, last: latest?.date || null, runs: daily.length },
  definitions: {
    pass_rate: "passed / (total - needs_key); installs we can judge without an API key",
    needs_key: "auth-gated: the keyless sandbox stopped at authentication; never counted as failed",
    failed: "install or load did not pass and was not auth-gated",
    streak: "consecutive nightly runs where every install for that add-on passed; calendar gaps between runs do not break a streak",
    movers: "slug+agent status changes between the latest nightly run and the prior run; needs_key is its own bucket"
  },
  kpis,
  daily: daily.map(({ report_mismatch, ...d }) => d),
  agents: agentSeries,
  reliable: reliableAll,
  movers,
  links: {
    page: SITE_URL + "/trends/",
    json: SITE_URL + "/api/trends.json",
    latest_report: SITE_URL + "/reports/latest/",
    api_docs: SITE_URL + "/api/"
  }
};

export default {
  daily,
  dates,
  latest,
  prior,
  first,
  kpis,
  agents: A.map(a => ({ key: a, name: NAME[a], color: COLOR[a], latest: latest ? latest.agents[a] : null })),
  agentSeries,
  reliable: reliableAll.slice(0, 25),
  reliableCount: reliableAll.length,
  movers,
  overallSvg,
  agentSvg,
  title: "Historical reliability and nightly stability trends",
  desc,
  datasetLd,
  crumbLd,
  api,
  chartData: {
    dates,
    overall: daily.map(d => d.pass_rate),
    agents: Object.fromEntries(A.map(a => [a, daily.map(d => d.agents[a].pass_rate)])),
    names: NAME,
    colors: COLOR
  }
};
