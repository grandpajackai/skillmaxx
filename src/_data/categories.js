// Build-time data for /categories/ and /categories/<slug>/.
// Groups every catalog add-on (skills.js) and scores each group from the latest
// nightly rows (latestRows.json). Auth-gated results stay needs_key, never Failed.
import fs from "fs";
import skills from "./skills.js";

const rd = p => { try { return JSON.parse(fs.readFileSync(new URL(p, import.meta.url))); } catch { return null; } };
const LR = rd("./latestRows.json") || { date: null, rows: [] };
const A = ["claude_code", "codex", "grok_build", "cursor", "pi"];
const NAME = { claude_code: "Claude Code", codex: "Codex", grok_build: "Grok Build", cursor: "Cursor", pi: "Pi" };
const SLUG = { claude_code: "claude-code", codex: "codex", grok_build: "grok-build", cursor: "cursor", pi: "pi" };
const URL0 = (process.env.SITE_URL || "https://grandpajackai.github.io/skillmaxx").replace(/\/$/, "");
const ORG = { "@type": "Organization", name: "SkillMaxx", url: URL0 + "/" };

const COPY = {
  development: "Plugins, skills and MCP servers for writing, reviewing, testing and shipping code.",
  productivity: "Add-ons for docs, tasks, calendars, CRM and everyday work inside a coding agent.",
  "mcp servers": "npm packages and reference MCP servers listed in the SkillMaxx catalog.",
  database: "Add-ons that connect coding agents to databases, warehouses and data platforms.",
  monitoring: "Observability, logging, tracing and incident add-ons for coding agents.",
  security: "Security scanning, secrets, identity and compliance add-ons for coding agents.",
  other: "Catalog add-ons that sit outside a more specific SkillMaxx category.",
  design: "Design, UI, theme and creative-production add-ons for coding agents.",
  deployment: "Add-ons for hosting, shipping and deploying applications from a coding agent.",
  utilities: "General-purpose helpers for files, memory, reasoning, web access and similar tasks.",
  "education & research": "Learning, research and scientific add-ons for coding agents.",
  communication: "Chat, email and messaging add-ons for coding agents.",
  automation: "Workflow and automation add-ons for coding agents.",
  media: "Media creation and playback add-ons for coding agents."
};

const fmt = d => {
  if (!d) return "";
  const [y, m, dd] = d.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, dd)).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
};
const date = LR.date;
const dateLabel = fmt(date);
const st = {};
for (const r of LR.rows || []) st[`${r.s}|${r.a}`] = r.st;

const slugify = key => String(key || "other").toLowerCase().replace(/&/g, "and").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "other";
const rateOf = (pass, tested) => (tested ? Math.round(pass * 1000 / tested) / 10 : 0);
const byName = (x, y) => x.name.replace(/^@/, "").localeCompare(y.name.replace(/^@/, ""), "en", { sensitivity: "base" });
const statusOf = (slug, agent) => st[`${slug}|${agent}`] || null;
const isFail = v => v && v !== "pass" && v !== "needs_key";

// Descriptions must land in 120-155 characters with no ellipsis.
const fit = t => {
  let s = String(t || "").replace(/\s+/g, " ").trim();
  if (s.length > 155) {
    let cut = s.slice(0, 155);
    const sp = cut.lastIndexOf(" ");
    if (sp >= 120) cut = cut.slice(0, sp);
    s = cut.replace(/[.,;:!?-]+$/, "");
  }
  const pads = [" Updated after each nightly run.", " Full lists on SkillMaxx.", " See how we test."];
  let i = 0;
  while (s.length < 120 && i < 12) {
    const p = pads[i % pads.length];
    if (s.length + p.length <= 155) s += p;
    else break;
    i++;
  }
  if (s.length > 155) s = s.slice(0, 155).replace(/\s+\S*$/, "").replace(/[.,;:!?-]+$/, "");
  return s;
};

const crumbs = items => ({
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  itemListElement: items.map(([n, u], i) => ({ "@type": "ListItem", position: i + 1, name: n, item: URL0 + u }))
});
const collectionLd = (name, desc, url, items) => ({
  "@context": "https://schema.org",
  "@type": "CollectionPage",
  name,
  description: desc,
  url: URL0 + url,
  isPartOf: { "@type": "WebSite", name: "SkillMaxx", url: URL0 + "/" },
  publisher: ORG,
  dateModified: date,
  mainEntity: {
    "@type": "ItemList",
    name,
    numberOfItems: items.length,
    itemListElement: items.slice(0, 100).map((it, i) => ({
      "@type": "ListItem",
      position: i + 1,
      name: it.name,
      url: URL0 + it.url
    }))
  }
});

const LABEL = {
  pass: "Tested ✓",
  needs_key: "Requires API key / OAuth",
  broken: "Failed",
  pending: "Pending (re-checking)",
  flaky: "Flaky"
};
const UI = { pass: "tested", needs_key: "needs_key", broken: "failed", pending: "failed", flaky: "failed" };

const rowFor = s => {
  const cells = A.map(a => {
    const v = statusOf(s.slug, a);
    return { a, name: NAME[a], slug: SLUG[a], st: v, label: v ? LABEL[v] : "Not tested", ui: v ? UI[v] : "unknown" };
  });
  const tested = cells.filter(c => c.st);
  const passed = tested.filter(c => c.st === "pass");
  const keyed = tested.filter(c => c.st === "needs_key");
  const failed = tested.filter(c => isFail(c.st));
  let bucket = "other";
  if (passed.length) bucket = "passing";
  else if (keyed.length) bucket = "auth";
  return {
    slug: s.slug,
    name: s.name,
    typeLabel: s.typeLabel,
    catLabel: s.catLabel,
    sponsor: s.slug === "browserless",
    cells,
    tested: tested.length,
    passed: passed.length,
    keyed: keyed.length,
    failed: failed.length,
    passNames: passed.map(c => c.name),
    keyNames: keyed.map(c => c.name),
    bucket
  };
};

const grouped = {};
for (const s of skills) {
  const key = s.category || "other";
  (grouped[key] ||= { key, label: s.catLabel, items: [] }).items.push(s);
}

const list = Object.values(grouped)
  .filter(g => g.items.length)
  .map(g => {
    const slug = slugify(g.key);
    const rows = g.items.map(rowFor);
    const passingAddons = rows.filter(r => r.bucket === "passing").sort((x, y) => y.passed - x.passed || byName(x, y));
    const authAddons = rows.filter(r => r.bucket === "auth").sort((x, y) => y.keyed - x.keyed || byName(x, y));
    const otherAddons = rows.filter(r => r.bucket === "other").sort(byName);
    let installs = 0, passInstalls = 0, keyInstalls = 0, failInstalls = 0;
    for (const r of rows) {
      installs += r.tested;
      passInstalls += r.passed;
      keyInstalls += r.keyed;
      failInstalls += r.failed;
    }
    const perAgent = A.map(a => {
      const tested = rows.filter(r => statusOf(r.slug, a));
      const pass = tested.filter(r => statusOf(r.slug, a) === "pass").length;
      const needsKey = tested.filter(r => statusOf(r.slug, a) === "needs_key").length;
      const broken = tested.filter(r => isFail(statusOf(r.slug, a))).length;
      return { a, name: NAME[a], slug: SLUG[a], tested: tested.length, pass, needsKey, broken, rate: rateOf(pass, tested.length) };
    }).filter(x => x.tested);
    const noun = /mcp/i.test(g.label) ? "MCP servers" : `${g.label.toLowerCase()} add-ons`;
    const nounCount = n => /mcp/i.test(g.label) ? `${n} MCP server${n === 1 ? "" : "s"}` : `${n} ${g.label.toLowerCase()} add-on${n === 1 ? "" : "s"}`;
    const description = COPY[g.key] || `${g.label} skills, plugins and MCP servers in the SkillMaxx catalog.`;
    const title = /mcp/i.test(g.label)
      ? "MCP servers for coding agents, install-tested"
      : `${g.label} add-ons for coding agents, install-tested`;
    const h1 = /mcp/i.test(g.label)
      ? "MCP servers for Claude Code, Codex, Grok Build, Cursor and Pi"
      : `${g.label} skills, plugins and MCP servers`;
    const rate = rateOf(passInstalls, installs);
    const top = passingAddons.slice(0, 3);
    const desc = fit(`${passingAddons.length} of ${nounCount(g.items.length)} passed a SkillMaxx install test on ${dateLabel}. ${installs} install${installs === 1 ? "" : "s"} across five coding agents.`);
    const url = `/categories/${slug}/`;
    const ldItems = (passingAddons.length ? passingAddons : rows).map(r => ({ name: r.name, url: `/skills/${r.slug}/` }));
    return {
      key: g.key,
      slug,
      label: g.label,
      noun,
      title,
      h1,
      description,
      desc,
      url,
      addons: g.items.length,
      installs,
      passing: passingAddons.length,
      passingInstalls: passInstalls,
      authGated: authAddons.length,
      authGatedInstalls: keyInstalls,
      failing: otherAddons.length,
      failingInstalls: failInstalls,
      rate,
      perAgent,
      passingAddons,
      authAddons,
      otherAddons,
      topPassing: top,
      bestHref: `/best/${slug}/`,
      ld: [
        collectionLd(h1, desc, url, ldItems),
        crumbs([["SkillMaxx", "/"], ["Categories", "/categories/"], [g.label, url]])
      ]
    };
  })
  .sort((a, b) => b.addons - a.addons || a.label.localeCompare(b.label));

const bySlug = Object.fromEntries(list.map(c => [c.slug, c]));
const totals = list.reduce((t, c) => {
  t.addons += c.addons;
  t.installs += c.installs;
  t.passing += c.passing;
  t.passingInstalls += c.passingInstalls;
  t.authGated += c.authGated;
  t.failing += c.failing;
  return t;
}, { addons: 0, installs: 0, passing: 0, passingInstalls: 0, authGated: 0, failing: 0 });
totals.rate = rateOf(totals.passingInstalls, totals.installs);

const hubTitle = "Agent add-on categories, install-tested nightly";
const hubH1 = "Browse agent skills, plugins and MCP servers by category";
const hubDesc = fit(`${list.length} categories covering ${totals.addons} add-ons. ${totals.passing} passed a SkillMaxx install test on ${dateLabel} in Claude Code, Codex, Cursor, Grok Build or Pi.`);
const hub = {
  title: hubTitle,
  h1: hubH1,
  desc: hubDesc,
  ld: [
    collectionLd(hubH1, hubDesc, "/categories/", list.map(c => ({ name: c.label, url: c.url }))),
    crumbs([["SkillMaxx", "/"], ["Categories", "/categories/"]])
  ]
};

export default { date, dateLabel, list, bySlug, totals, hub, agents: A.map(a => ({ key: a, name: NAME[a], slug: SLUG[a] })) };
