// Build-time pair compatibility for /tools/migration-checker/.
// Every count comes from the latest nightly rows and the catalog. Nothing is typed by hand.
import fs from "fs";
import skills from "./skills.js";

const rd = (p) => {
  try {
    return JSON.parse(fs.readFileSync(new URL(p, import.meta.url)));
  } catch {
    return null;
  }
};
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const SLUG = { claude_code: "claude-code", codex: "codex", grok_build: "grok-build", cursor: "cursor", pi: "pi" };

const fmt = (d) => {
  if (!d) return "";
  const [y, m, dd] = d.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, dd)).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    timeZone: "UTC",
  });
};

const st = {};
for (const r of LR.rows || []) st[`${r.s}|${r.a}`] = r.st;
const statusOf = (slug, agent) => st[`${slug}|${agent}`] || null;
const isFail = (v) => v && v !== "pass" && v !== "needs_key";
const rateOf = (n, d) => (d ? Math.round((n * 1000) / d) / 10 : 0);

const popularWanted = [
  "playwright",
  "browserless",
  "mcp-filesystem",
  "mcp-fetch",
  "mcp-memory",
  "github",
  "sentry",
  "supabase",
  "context7",
  "firecrawl",
  "notion-mcp-server",
  "chrome-devtools-mcp",
  "stripe",
  "linear",
];
const bySlug = Object.fromEntries(skills.map((s) => [s.slug, s]));
const popular = popularWanted.filter((slug) => bySlug[slug]).map((slug) => ({ slug, name: bySlug[slug].name }));

const unordered = [];
for (let i = 0; i < A.length; i++) {
  for (let j = i + 1; j < A.length; j++) {
    const ak = A[i];
    const bk = A[j];
    let overlap = 0;
    let bothPass = 0;
    let aPass = 0;
    let bPass = 0;
    let aOnlyPass = 0;
    let bOnlyPass = 0;
    for (const s of skills) {
      const sa = statusOf(s.slug, ak);
      const sb = statusOf(s.slug, bk);
      if (!sa || !sb) continue;
      overlap++;
      if (sa === "pass") aPass++;
      if (sb === "pass") bPass++;
      if (sa === "pass" && sb === "pass") bothPass++;
      if (sa === "pass" && sb !== "pass") aOnlyPass++;
      if (sb === "pass" && sa !== "pass") bOnlyPass++;
    }
    unordered.push({
      a: ak,
      b: bk,
      aName: NAME[ak],
      bName: NAME[bk],
      aSlug: SLUG[ak],
      bSlug: SLUG[bk],
      compareSlug: `${SLUG[ak]}-vs-${SLUG[bk]}`,
      overlap,
      bothPass,
      aPass,
      bPass,
      aOnlyPass,
      bOnlyPass,
      bothPassRate: rateOf(bothPass, overlap),
    });
  }
}

const directed = [];
for (const from of A) {
  for (const to of A) {
    if (from === to) continue;
    let fromPass = 0;
    let ready = 0;
    let needsKey = 0;
    let fail = 0;
    let untested = 0;
    for (const s of skills) {
      if (statusOf(s.slug, from) !== "pass") continue;
      fromPass++;
      const dest = statusOf(s.slug, to);
      if (dest === "pass") ready++;
      else if (dest === "needs_key") needsKey++;
      else if (isFail(dest)) fail++;
      else untested++;
    }
    directed.push({
      from,
      to,
      fromName: NAME[from],
      toName: NAME[to],
      fromSlug: SLUG[from],
      toSlug: SLUG[to],
      fromPass,
      ready,
      needsKey,
      fail,
      untested,
      blocked: fail + untested,
      readiness: rateOf(ready, fromPass),
    });
  }
}

const featured = [
  ["cursor", "claude_code"],
  ["claude_code", "codex"],
  ["claude_code", "cursor"],
  ["cursor", "grok_build"],
  ["codex", "claude_code"],
].map(([from, to]) => directed.find((d) => d.from === from && d.to === to));

export default {
  date: LR.date || null,
  dateLabel: fmt(LR.date),
  addons: skills.length,
  agents: A.map((id) => ({ id, name: NAME[id], slug: SLUG[id] })),
  popular,
  unordered,
  directed,
  featured,
};
