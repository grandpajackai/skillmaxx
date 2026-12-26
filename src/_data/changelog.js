// Nightly reliability changelog from the same canonical snapshots as /trends/:
// testing/results/*.json, classified with the same auth-gated rules as trends.js
// and testing/daily_report.py. needs_key is never counted as Failed. Nothing
// here is invented: every row is a real slug+agent (or slug) diff.
import fs from "fs";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const RESULTS_DIR = new URL("../../testing/results/", import.meta.url);
const SKILLS = rd("../../data/skills.json") || { items: [] };
const SITE_URL = (process.env.SITE_URL || "https://grandpajackai.github.io/skillmaxx").replace(/\/$/, "");
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const AUTH = /(api[_ -]?key|access[_ ]token|_token\b|\btoken (is )?(required|missing|not set)|environment variables?\b.{0,40}(not set|required|missing)|(missing|invalid) (required )?environment|is not set|credentials?\b|unauthori[sz]ed|\b401\b|personal access token|needs authentication|requires[_ ]authentication|requires authentication|authenticate via oauth|\boauth\b|mcp login|please run:.{0,40}login|login required|sign[- ]?in required|auth required|no .{0,80}(api[_ -]?)?token)/i;
const NAMES = Object.fromEntries((SKILLS.items || []).map(s => [s.slug, s.name]));
const nm = s => NAMES[s] || s;
const rate = (pass, tested) => tested ? Math.round(pass * 1000 / tested) / 10 : 0;
const logText = r => ((r && r.log) || "") + "\n" + ((r && r.first_log) || "");
const authLog = t => AUTH.test(t || "");
const bucket = st => st === "pass" ? "pass" : st === "needs_key" ? "needs_key" : "fail";
const LABEL = { pass: "Passed", needs_key: "Requires API key / OAuth", fail: "Failed" };
const labelOf = st => LABEL[bucket(st)] || "Failed";
const byName = (x, y) => x.name.localeCompare(y.name, "en", { sensitivity: "base" }) || (x.agent || "").localeCompare(y.agent || "") || (x.slug || "").localeCompare(y.slug || "");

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

function summarize(rows) {
  const list = Object.values(rows || {});
  const pass = list.filter(x => x.st === "pass").length;
  const needs_key = list.filter(x => x.st === "needs_key").length;
  const failed = list.filter(x => bucket(x.st) === "fail").length;
  const total = list.length;
  const tested = total - needs_key;
  return {
    addons: new Set(list.map(x => x.slug)).size,
    total,
    tested,
    pass,
    needs_key,
    failed,
    pass_rate: rate(pass, tested)
  };
}

function addDays(iso, n) {
  const [y, m, d] = String(iso).split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d + n));
  return dt.toISOString().slice(0, 10);
}

function pickWeekAgo(runs, latestDate) {
  if (!runs.length) return null;
  const target = addDays(latestDate, -7);
  const exact = runs.find(r => r.date === target);
  if (exact) return exact;
  const onOrBefore = [...runs].reverse().find(r => r.date <= target);
  if (onOrBefore) return onOrBefore;
  return runs[0];
}

function pairItem(cur, prev) {
  return {
    slug: cur.slug,
    name: nm(cur.slug),
    agent: cur.agent,
    agent_name: NAME[cur.agent] || cur.agent,
    from: prev.st,
    to: cur.st,
    from_bucket: bucket(prev.st),
    to_bucket: bucket(cur.st),
    from_label: labelOf(prev.st),
    to_label: labelOf(cur.st),
    url: `/skills/${cur.slug}/`
  };
}

function skillOverall(rows, slug) {
  const mine = Object.values(rows).filter(r => r.slug === slug);
  if (!mine.length) return null;
  if (mine.some(r => bucket(r.st) === "fail")) return "fail";
  if (mine.every(r => r.st === "pass")) return "pass";
  if (mine.some(r => r.st === "needs_key") && mine.every(r => r.st === "pass" || r.st === "needs_key")) return "needs_key";
  return "fail";
}

function diffWindows(prevRows, curRows) {
  const recoveries = [], regressions = [], newly_auth_gated = [], newly_ungated = [];
  const skill_recoveries = [], skill_regressions = [];
  if (!prevRows || !curRows) {
    return { recoveries, regressions, newly_auth_gated, newly_ungated, skill_recoveries, skill_regressions, newly_added: [] };
  }
  for (const [k, cur] of Object.entries(curRows)) {
    const prev = prevRows[k];
    if (!prev) continue;
    const a = bucket(prev.st), b = bucket(cur.st);
    if (a === b) continue;
    const item = pairItem(cur, prev);
    if (a === "fail" && b === "pass") recoveries.push(item);
    else if (a === "pass" && b === "fail") regressions.push(item);
    else if (b === "needs_key") newly_auth_gated.push(item);
    else if (a === "needs_key") newly_ungated.push(item);
  }
  const prevSlugs = new Set(Object.values(prevRows).map(r => r.slug));
  const curSlugs = new Set(Object.values(curRows).map(r => r.slug));
  for (const slug of curSlugs) {
    if (!prevSlugs.has(slug)) continue;
    const from = skillOverall(prevRows, slug), to = skillOverall(curRows, slug);
    if (!from || !to || from === to) continue;
    const item = {
      slug,
      name: nm(slug),
      from,
      to,
      from_bucket: from,
      to_bucket: to,
      from_label: LABEL[from] || from,
      to_label: LABEL[to] || to,
      url: `/skills/${slug}/`
    };
    if (from === "fail" && to === "pass") skill_recoveries.push(item);
    else if (from === "pass" && to === "fail") skill_regressions.push(item);
  }
  recoveries.sort(byName); regressions.sort(byName);
  newly_auth_gated.sort(byName); newly_ungated.sort(byName);
  skill_recoveries.sort(byName); skill_regressions.sort(byName);
  return { recoveries, regressions, newly_auth_gated, newly_ungated, skill_recoveries, skill_regressions };
}

function newlyAdded(prevRows, curRows) {
  if (!curRows) return [];
  const prevSlugs = new Set(Object.values(prevRows || {}).map(r => r.slug));
  const bySlug = {};
  for (const r of Object.values(curRows)) {
    if (prevSlugs.has(r.slug)) continue;
    (bySlug[r.slug] ||= []).push(r);
  }
  return Object.entries(bySlug).map(([slug, rows]) => {
    const agents = rows.map(r => ({
      agent: r.agent,
      agent_name: NAME[r.agent] || r.agent,
      status: r.st,
      bucket: bucket(r.st),
      label: labelOf(r.st)
    })).sort((x, y) => x.agent.localeCompare(y.agent));
    return {
      slug,
      name: nm(slug),
      url: `/skills/${slug}/`,
      agents,
      pass: agents.filter(a => a.bucket === "pass").length,
      needs_key: agents.filter(a => a.bucket === "needs_key").length,
      failed: agents.filter(a => a.bucket === "fail").length
    };
  }).sort(byName);
}

function windowPayload(prevMeta, curMeta, prevRows, curRows, prevSummary, curSummary) {
  const diffs = diffWindows(prevRows, curRows);
  const added = newlyAdded(prevRows, curRows);
  const auth_gated_changes = [
    ...diffs.newly_auth_gated.map(x => ({ ...x, change: "newly_auth_gated" })),
    ...diffs.newly_ungated.map(x => ({ ...x, change: "newly_ungated" }))
  ].sort(byName);
  return {
    from_date: prevMeta?.date || null,
    to_date: curMeta?.date || null,
    from_pass_rate: prevSummary?.pass_rate ?? null,
    to_pass_rate: curSummary?.pass_rate ?? null,
    net_pass_rate_delta: prevSummary && curSummary ? Math.round((curSummary.pass_rate - prevSummary.pass_rate) * 10) / 10 : null,
    installs_tested: curSummary?.total ?? null,
    recoveries: diffs.recoveries,
    regressions: diffs.regressions,
    newly_added: added,
    newly_auth_gated: diffs.newly_auth_gated,
    newly_ungated: diffs.newly_ungated,
    auth_gated_changes,
    skill_recoveries: diffs.skill_recoveries,
    skill_regressions: diffs.skill_regressions,
    counts: {
      recoveries: diffs.recoveries.length,
      regressions: diffs.regressions.length,
      newly_added: added.length,
      newly_auth_gated: diffs.newly_auth_gated.length,
      newly_ungated: diffs.newly_ungated.length,
      auth_gated_changes: auth_gated_changes.length,
      skill_recoveries: diffs.skill_recoveries.length,
      skill_regressions: diffs.skill_regressions.length
    }
  };
}

const runs = loadRuns();
const classified = runs.map((r, i) => classifyRun(r.run, i ? runs[i - 1].run : null));
const summaries = classified.map(summarize);
const latestIdx = runs.length - 1;
const prevIdx = runs.length > 1 ? runs.length - 2 : -1;
const latest = latestIdx >= 0 ? runs[latestIdx] : null;
const prior = prevIdx >= 0 ? runs[prevIdx] : null;
const weekRun = latest ? pickWeekAgo(runs.slice(0, latestIdx), latest.date) : null;
const weekIdx = weekRun ? runs.findIndex(r => r.date === weekRun.date && r.file === weekRun.file) : -1;

const last_24h = windowPayload(
  prior, latest,
  prevIdx >= 0 ? classified[prevIdx] : null,
  latestIdx >= 0 ? classified[latestIdx] : null,
  prevIdx >= 0 ? summaries[prevIdx] : null,
  latestIdx >= 0 ? summaries[latestIdx] : null
);
const last_7d = windowPayload(
  weekIdx >= 0 ? runs[weekIdx] : null, latest,
  weekIdx >= 0 ? classified[weekIdx] : null,
  latestIdx >= 0 ? classified[latestIdx] : null,
  weekIdx >= 0 ? summaries[weekIdx] : null,
  latestIdx >= 0 ? summaries[latestIdx] : null
);

const latestSummary = latestIdx >= 0 ? summaries[latestIdx] : null;
const kpis = {
  latest_run_date: latest?.date || null,
  previous_run_date: prior?.date || null,
  week_comparison_date: weekIdx >= 0 ? runs[weekIdx].date : null,
  installs_tested: latestSummary?.total ?? null,
  addons_tested: latestSummary?.addons ?? null,
  latest_pass: latestSummary?.pass ?? null,
  latest_needs_key: latestSummary?.needs_key ?? null,
  latest_failed: latestSummary?.failed ?? null,
  latest_pass_rate: latestSummary?.pass_rate ?? null,
  previous_pass_rate: prevIdx >= 0 ? summaries[prevIdx].pass_rate : null,
  week_pass_rate: weekIdx >= 0 ? summaries[weekIdx].pass_rate : null,
  recoveries_24h: last_24h.counts.recoveries,
  regressions_24h: last_24h.counts.regressions,
  newly_added_24h: last_24h.counts.newly_added,
  net_pass_rate_delta_24h: last_24h.net_pass_rate_delta,
  recoveries_7d: last_7d.counts.recoveries,
  regressions_7d: last_7d.counts.regressions,
  newly_added_7d: last_7d.counts.newly_added,
  net_pass_rate_delta_7d: last_7d.net_pass_rate_delta,
  auth_gated_changes_24h: last_24h.counts.auth_gated_changes,
  auth_gated_changes_7d: last_7d.counts.auth_gated_changes
};

const desc = latest
  ? `Nightly SkillMaxx changelog of recoveries, regressions, and new add-ons from ${prior?.date || latest.date} to ${latest.date}. needs_key stays auth-gated.`
  : "Nightly SkillMaxx changelog of recoveries, regressions, and newly added add-ons from real install-test snapshots.";

const collectionLd = {
  "@context": "https://schema.org",
  "@type": "CollectionPage",
  name: "SkillMaxx nightly reliability changelog and regressions watchlist",
  description: desc,
  url: SITE_URL + "/changelog/",
  dateModified: latest?.date || null,
  isAccessibleForFree: true,
  publisher: { "@type": "Organization", name: "SkillMaxx", url: SITE_URL + "/" },
  mainEntity: {
    "@type": "ItemList",
    name: "Latest recoveries and regressions",
    numberOfItems: last_24h.counts.recoveries + last_24h.counts.regressions,
    itemListElement: [...last_24h.regressions, ...last_24h.recoveries].slice(0, 50).map((item, i) => ({
      "@type": "ListItem",
      position: i + 1,
      name: `${item.name} · ${item.agent_name}: ${item.from_label} → ${item.to_label}`,
      url: SITE_URL + item.url
    }))
  }
};
const crumbLd = {
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  itemListElement: [
    { "@type": "ListItem", position: 1, name: "SkillMaxx", item: SITE_URL + "/" },
    { "@type": "ListItem", position: 2, name: "Changelog", item: SITE_URL + "/changelog/" }
  ]
};

const api = {
  run_date: latest?.date || null,
  previous_date: prior?.date || null,
  week_comparison_date: kpis.week_comparison_date,
  definitions: {
    pass_rate: "passed / (total - needs_key); installs we can judge without an API key",
    needs_key: "auth-gated: the keyless sandbox stopped at authentication; never counted as failed",
    recoveries: "slug+agent pairs that moved from fail to pass; needs_key is not treated as fail",
    regressions: "slug+agent pairs that moved from pass to fail; needs_key is not treated as fail",
    newly_added: "add-on slugs present in the later snapshot that were absent from the earlier snapshot",
    auth_gated_changes: "pairs that became needs_key or left needs_key between the two snapshots",
    last_24h: "latest nightly snapshot versus the previous nightly snapshot",
    last_7d: "latest nightly snapshot versus the snapshot on or nearest before seven days prior"
  },
  kpis,
  last_24h,
  last_7d,
  links: {
    page: SITE_URL + "/changelog/",
    json: SITE_URL + "/api/changelog.json",
    trends: SITE_URL + "/trends/",
    reports: SITE_URL + "/reports/",
    feed: SITE_URL + "/feed.xml",
    api_docs: SITE_URL + "/api/"
  }
};

export default {
  latest: latest ? { date: latest.date, run_at: latest.run.run_at || null, ...latestSummary } : null,
  prior: prior ? { date: prior.date, ...summaries[prevIdx] } : null,
  week: weekIdx >= 0 ? { date: runs[weekIdx].date, ...summaries[weekIdx] } : null,
  kpis,
  last_24h,
  last_7d,
  windows: [
    { key: "24h", label: "Last 24h Diff", data: last_24h },
    { key: "7d", label: "Last 7 Days", data: last_7d }
  ],
  agents: A.map(a => ({ key: a, name: NAME[a] })),
  title: "Nightly reliability changelog and regressions watchlist",
  desc,
  collectionLd,
  crumbLd,
  api
};
